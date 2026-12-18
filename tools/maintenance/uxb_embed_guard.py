"""Gomulu calisma zamani ureticileri icin ortak koruma (tek dogruluk kaynagi: okunur kaynak dosya).

Uretilen her .fbs'nin basinda bir damga satiri bulunur:
    ' uxb-embed: source=<goreli yol> source-sha256=<hex> body-sha256=<hex>
  * body-sha256  : damga satiri haric uretilmis metnin ozeti -> elle duzenleme tespiti
  * source-sha256: hedefin hangi kaynak iceriginden uretildigi -> eski kaynakla ezme tespiti

Yazma karari (hedef baska icerige donusecekse):
  1. hedef yok                                        -> yaz
  2. icerik ayni (satir sonu LF'ye normalize)         -> dokunma
  3. damgali hedefin govdesi damgayla uyusmuyor       -> RET (elle duzenlenmis)
  4. hedef kaynaktan YENI (mtime) ve baska kaynaktan  -> RET (eski kaynak yeni hedefi ezerdi)
     uretilmis (damga source-sha256 farkli ya da damga yok)
  5. aksi halde                                       -> yaz
--force 3/4'u gecer; uzerine yazilan hedefin kopyasi once _work/embed_yedek/<yol>.<zaman> altina alinir.
--check hic yazmaz; eski ya da elle duzenlenmis hedef varsa cikis kodu 3.
Cikis kodlari: 0 tamam, 2 ret, 3 check basarisiz.  Uretilen dosya LF yazilir (.gitattributes: *.fbs eol=lf).
"""
from __future__ import annotations

import hashlib
import shutil
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

STAMP_PREFIX = "' uxb-embed:"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def _norm(text: str) -> str:
    return text.replace('\r\n', '\n').replace('\r', '\n')


def _split_stamp(text: str) -> tuple[dict[str, str] | None, str]:
    lines = _norm(text).split('\n')
    for i, line in enumerate(lines[:8]):
        if line.startswith(STAMP_PREFIX):
            fields = dict(p.split('=', 1) for p in line[len(STAMP_PREFIX):].split() if '=' in p)
            return fields, '\n'.join(lines[:i] + lines[i + 1:])
    return None, '\n'.join(lines)


@dataclass
class EmbedTarget:
    name: str
    source: Path
    target: Path
    render: Callable[[list[str]], list[str]]   # kaynak satirlari -> uretilen satirlar (damgasiz)

    def build(self, root: Path) -> tuple[str, str]:
        src_text = _norm(self.source.read_text(encoding='utf-8'))
        body_lines = self.render(src_text.split('\n')[:-1] if src_text.endswith('\n') else src_text.split('\n'))
        body = '\n'.join(body_lines)
        rel = self.source.relative_to(root).as_posix()
        stamp = f"{STAMP_PREFIX} source={rel} source-sha256={_sha(src_text)} body-sha256={_sha(body)}"
        # damga govdenin ilk satirindan hemen sonra (ilk 8 satir icinde aranir)
        first, rest = body_lines[0], body_lines[1:]
        return '\n'.join([first, stamp] + rest), _sha(src_text)


def basic_string_lines(source_lines: Iterable[str]) -> list[str]:
    return ['    s &= "' + line.replace('"', '""') + '" & Chr(10)' for line in source_lines]


def run(root: Path, targets: list[EmbedTarget], check: bool, force: bool) -> int:
    rc = 0
    for t in targets:
        new_text, src_sha = t.build(root)
        rel = t.target.relative_to(root).as_posix()
        if not t.target.exists():
            if check:
                print(f"[STALE] {rel}: hedef yok"); rc = 3; continue
            t.target.parent.mkdir(parents=True, exist_ok=True)
            t.target.write_text(new_text, encoding='utf-8', newline='\n')
            print(f"[YAZILDI] {rel} (yeni)"); continue
        old_text = t.target.read_text(encoding='utf-8')
        if _norm(old_text) == new_text:
            print(f"[GUNCEL] {rel}"); continue
        stamp, old_body = _split_stamp(old_text)
        _, new_body = _split_stamp(new_text)
        if stamp is None and _norm(old_body) == new_body:
            # damgasiz eski uretim, icerik birebir ayni: yalniz damga eklenir (guvenli gecis)
            if check:
                print(f"[STALE] {rel}: damga eksik (icerik guncel)"); rc = 3; continue
            t.target.write_text(new_text, encoding='utf-8', newline='\n')
            print(f"[YAZILDI] {rel} (damga eklendi, icerik ayni)"); continue
        reasons = []
        if stamp is not None and stamp.get('body-sha256') != _sha(old_body):
            reasons.append('hedef elle duzenlenmis (govde damgayla uyusmuyor)')
        newer = t.target.stat().st_mtime > t.source.stat().st_mtime
        other_source = stamp is None or stamp.get('source-sha256') != src_sha
        if newer and other_source:
            reasons.append('hedef kaynaktan yeni ve baska bir kaynak iceriginden uretilmis '
                           '(kaynak eski olabilir; once guncel kaynagi alin)')
        if check:
            print(f"[STALE] {rel}: gomulu metin kaynakla esit degil" + (f"; {'; '.join(reasons)}" if reasons else ''))
            rc = 3; continue
        if reasons and not force:
            print(f"[RET] {rel}: {'; '.join(reasons)}. Bilerek ezmek icin --force (hedefin kopyasi alinir).")
            rc = max(rc, 2); continue
        if force or reasons:
            stamp_ts = time.strftime('%Y%m%d_%H%M%S')
            backup = root / '_work' / 'embed_yedek' / f"{rel}.{stamp_ts}"
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(t.target, backup)
            print(f"[YEDEK] {rel} -> {backup.relative_to(root).as_posix()}")
        t.target.write_text(new_text, encoding='utf-8', newline='\n')
        print(f"[YAZILDI] {rel}")
    return rc


def main_for(targets_factory: Callable[[Path], dict[str, EmbedTarget]], default_root: Path, argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=str(default_root))
    ap.add_argument('--target', default='all', help='hedef adi ya da all')
    ap.add_argument('--check', action='store_true', help='yazmadan dogrula; eskiyse cikis 3')
    ap.add_argument('--force', action='store_true', help='korumalari gec; ustune yazilan hedefin kopyasi alinir')
    ns = ap.parse_args(argv)
    root = Path(ns.root).resolve()
    all_targets = targets_factory(root)
    if ns.target == 'all':
        chosen = list(all_targets.values())
    elif ns.target in all_targets:
        chosen = [all_targets[ns.target]]
    else:
        print(f"bilinmeyen hedef {ns.target}; secenekler: {', '.join(all_targets)}, all"); return 2
    return run(root, chosen, ns.check, ns.force)


if __name__ == '__main__':
    sys.exit('Bu modul dogrudan calistirilmaz; uxb_wasm_value_runtime.py / generate_js_runtime_fbs.py kullanin.')
