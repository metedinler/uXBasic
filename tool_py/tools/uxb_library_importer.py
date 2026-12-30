#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UXBc library bundle importer.

Imports module zip packages into UXBc without modifying compiler core.
- dry-run by default
- --apply performs copy
- conflicts are never silently overwritten
- different target is retired to zip+txt before replacement when --conflict retire

Expected package layout inside zip:
  UXBc/libs/<module>/
  UXBc/uxb/runtime_ext/<module>/
  UXBc/uxb/tests/<module>/
  UXBc/uxb/docs/
  UXBc/uxb/compiler/scripts/
"""

from __future__ import annotations

import argparse, csv, datetime as dt, hashlib, json, os, re, shutil, zipfile
from pathlib import Path
from typing import Dict, List, Any, Tuple


ALLOWED_PREFIXES = [
    "UXBc/libs/",
    "UXBc/uxb/runtime_ext/",
    "UXBc/uxb/tests/",
    "UXBc/uxb/docs/",
    "UXBc/uxb/compiler/scripts/",
    "UXBc/README_",
]

DENY_PARTS = {".git", "__pycache__", ".pytest_cache", "node_modules", "_work", "_release"}
DENY_EXTS = {".exe", ".obj", ".o", ".pdb", ".ilk", ".tmp", ".log"}


def find_root(start: Path) -> Path:
    p = start.resolve()
    for c in [p] + list(p.parents):
        if (c / "uxb" / "src").is_dir():
            return c
    raise SystemExit("UXBc root not found")


def sha256_bytes(data: bytes) -> str:
    h = hashlib.sha256(); h.update(data); return h.hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_rel_from_zip(name: str) -> str | None:
    n = name.replace("\\", "/").lstrip("/")
    if not any(n.startswith(p) for p in ALLOWED_PREFIXES):
        return None
    if n.endswith("/"):
        return None
    parts = n.split("/")
    if any(part in DENY_PARTS for part in parts):
        return None
    if Path(n).suffix.lower() in DENY_EXTS:
        return None
    if ".." in parts:
        return None
    if n.startswith("UXBc/"):
        return n[len("UXBc/"):]
    return None


def infer_module_info(zip_path: Path) -> Dict[str, Any]:
    modules, runtimes, tests, docs, scripts = set(), set(), set(), [], []
    with zipfile.ZipFile(zip_path, "r") as z:
        for n in z.namelist():
            rel = safe_rel_from_zip(n)
            if rel is None:
                continue
            parts = rel.split("/")
            if len(parts) >= 2 and parts[0] == "libs":
                modules.add(parts[1])
            if len(parts) >= 3 and parts[0] == "uxb" and parts[1] == "runtime_ext":
                runtimes.add(parts[2])
            if len(parts) >= 3 and parts[0] == "uxb" and parts[1] == "tests":
                tests.add(parts[2])
            if rel.startswith("uxb/docs/"):
                docs.append(rel)
            if rel.startswith("uxb/compiler/scripts/"):
                scripts.append(rel)
    return {
        "zip": zip_path.name,
        "modules": sorted(modules),
        "runtime_ext": sorted(runtimes),
        "tests": sorted(tests),
        "doc_count": len(docs),
        "script_count": len(scripts),
        "sha256": sha256_file(zip_path),
        "bytes": zip_path.stat().st_size,
    }


def archive_target(root: Path, target: Path, retired_dir: Path, reason: str, source_zip: str) -> Dict[str, str]:
    rel = str(target.relative_to(root)).replace("\\", "/")
    safe = re.sub(r"[^A-Za-z0-9_.-]+", "__", rel)
    retired_dir.mkdir(parents=True, exist_ok=True)
    zip_path = retired_dir / (safe + ".zip")
    note_path = retired_dir / (safe + ".txt")
    i = 1
    while zip_path.exists():
        zip_path = retired_dir / (safe + f"__dup{i}.zip")
        note_path = retired_dir / (safe + f"__dup{i}.txt")
        i += 1

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as out:
        if target.is_file():
            out.write(target, rel)
        elif target.is_dir():
            for p in target.rglob("*"):
                if p.is_file():
                    out.write(p, str(p.relative_to(root)).replace("\\", "/"))

    note = f"""UXBc kütüphane import emekli kaydı

Orijinal yol:
{rel}

Neden emekli edildi:
{reason}

Yerine gelen paket:
{source_zip}

Tarih:
{dt.datetime.now().isoformat(timespec='seconds')}

Not:
Dosya silinmedi; bu zip içinde arşivlendi. Gerekirse orijinal yoluna geri açılabilir.
"""
    note_path.write_text(note, encoding="utf-8")
    if target.is_dir():
        shutil.rmtree(target)
    else:
        target.unlink()
    return {"retired_archive": str(zip_path.relative_to(root)).replace("\\", "/"), "retired_note": str(note_path.relative_to(root)).replace("\\", "/")}


def generate_headers(root: Path, registry: List[Dict[str, Any]], apply: bool) -> List[Dict[str, str]]:
    header_dir = root / "uxb" / "include" / "modules"
    main_header = root / "uxb" / "include" / "libs.uxmh"
    generated = []

    module_names = sorted({m for pkg in registry for m in pkg.get("modules", [])})
    if apply:
        header_dir.mkdir(parents=True, exist_ok=True)
        main_header.parent.mkdir(parents=True, exist_ok=True)

    for mod in module_names:
        header = header_dir / f"{mod}.uxmh"
        guard = f"UXB_LIB_{mod.upper()}_UXMH"
        text = f"""' Auto-generated UXBc library header for {mod}
#ifndef {guard}
#define {guard}

' Module wrapper source:
'   libs/{mod}/{mod}.bas

' Runtime extension, if present:
'   uxb/runtime_ext/{mod}/

' Tests, if present:
'   uxb/tests/{mod}/

#endif
"""
        generated.append({"module": mod, "header": str(header.relative_to(root)).replace("\\", "/")})
        if apply:
            header.write_text(text, encoding="utf-8")

    libs_text = ["' Auto-generated UXBc all-libraries header", "#ifndef UXB_ALL_LIBS_UXMH", "#define UXB_ALL_LIBS_UXMH", ""]
    for mod in module_names:
        libs_text.append(f'INCLUDE "modules/{mod}.uxmh"')
    libs_text.append("")
    libs_text.append("#endif")
    if apply:
        main_header.write_text("\n".join(libs_text), encoding="utf-8")

    return generated


def write_registry(root: Path, registry: List[Dict[str, Any]], actions: List[Dict[str, Any]], headers: List[Dict[str, str]], apply: bool) -> None:
    dist = root / "uxb" / "dist" / "libraries"
    libs = root / "uxb" / "libs"
    if apply:
        dist.mkdir(parents=True, exist_ok=True)
        libs.mkdir(parents=True, exist_ok=True)
    else:
        dist.mkdir(parents=True, exist_ok=True)

    report = {
        "schema_version": "uxb-library-import-1",
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "apply": apply,
        "packages": registry,
        "actions": actions,
        "headers": headers,
    }
    (dist / "library_import_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    (dist / "library_registry.json").write_text(json.dumps(registry, indent=2, ensure_ascii=False), encoding="utf-8")
    if apply:
        (libs / "uxb_library_registry.json").write_text(json.dumps(registry, indent=2, ensure_ascii=False), encoding="utf-8")

    with (dist / "library_registry.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["zip", "modules", "runtime_ext", "tests", "doc_count", "script_count", "bytes", "sha256"])
        for p in registry:
            w.writerow([p["zip"], ";".join(p["modules"]), ";".join(p["runtime_ext"]), ";".join(p["tests"]), p["doc_count"], p["script_count"], p["bytes"], p["sha256"]])
    if apply:
        shutil.copy2(dist / "library_registry.csv", libs / "uxb_library_registry.csv")

    with (dist / "library_conflicts.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["action", "target", "source_zip", "reason", "retired_archive"])
        for a in actions:
            if a.get("action") in {"conflict_retire", "conflict_fail", "skip_same"}:
                w.writerow([a.get("action"), a.get("target"), a.get("source_zip"), a.get("reason"), a.get("retired_archive", "")])

    md = ["# UXBc Library Import Report", ""]
    md.append(f"- apply: `{apply}`")
    md.append(f"- package_count: `{len(registry)}`")
    md.append(f"- action_count: `{len(actions)}`")
    md.append("")
    md.append("## Packages")
    md.append("| zip | modules | runtime_ext | tests |")
    md.append("|---|---|---|---|")
    for p in registry:
        md.append(f"| `{p['zip']}` | {', '.join(p['modules'])} | {', '.join(p['runtime_ext'])} | {', '.join(p['tests'])} |")
    md.append("")
    md.append("## Actions")
    md.append("| action | target | source | reason |")
    md.append("|---|---|---|---|")
    for a in actions[:500]:
        md.append(f"| {a.get('action')} | `{a.get('target','')}` | `{a.get('source_zip','')}` | {a.get('reason','')} |")
    (dist / "library_import_report.md").write_text("\n".join(md), encoding="utf-8")

    reg_md = ["# UXBc Library Registry", ""]
    for p in registry:
        reg_md.append(f"## {p['zip']}")
        reg_md.append(f"- modules: `{', '.join(p['modules'])}`")
        reg_md.append(f"- runtime_ext: `{', '.join(p['runtime_ext'])}`")
        reg_md.append(f"- tests: `{', '.join(p['tests'])}`")
        reg_md.append("")
    (dist / "library_registry.md").write_text("\n".join(reg_md), encoding="utf-8")


def import_bundle(root: Path, zip_dir: Path, apply: bool, conflict: str) -> int:
    zip_files = sorted(zip_dir.glob("*.zip"))
    if not zip_files:
        raise SystemExit(f"No zip files found in {zip_dir}")

    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    retired_dir = root / "uxb" / "_retired" / "library_import" / stamp
    actions: List[Dict[str, Any]] = []
    registry: List[Dict[str, Any]] = []

    for zp in zip_files:
        info = infer_module_info(zp)
        registry.append(info)
        with zipfile.ZipFile(zp, "r") as z:
            for n in z.namelist():
                rel = safe_rel_from_zip(n)
                if rel is None:
                    continue
                data = z.read(n)
                target = root / rel
                target_hash = sha256_file(target) if target.exists() and target.is_file() else None
                source_hash = sha256_bytes(data)

                if target.exists():
                    if target.is_file() and target_hash == source_hash:
                        actions.append({"action": "skip_same", "target": rel, "source_zip": zp.name, "reason": "Aynı hash; tekrar kopyalanmadı."})
                        continue
                    if not apply:
                        actions.append({"action": "would_conflict", "target": rel, "source_zip": zp.name, "reason": "Hedef farklı içerikle mevcut."})
                        continue
                    if conflict == "fail":
                        actions.append({"action": "conflict_fail", "target": rel, "source_zip": zp.name, "reason": "Hedef farklı içerikle mevcut."})
                        continue
                    retired = archive_target(root, target, retired_dir, "Kütüphane import sırasında farklı içerikli hedef dosya değiştiriliyor.", zp.name)
                    actions.append({"action": "conflict_retire", "target": rel, "source_zip": zp.name, "reason": "Eski hedef emekliye alındı.", **retired})

                actions.append({"action": "copy" if apply else "would_copy", "target": rel, "source_zip": zp.name, "reason": "Kütüphane dosyası."})
                if apply:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(data)

    headers = generate_headers(root, registry, apply)
    write_registry(root, registry, actions, headers, apply)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--zip-dir", default="library_bundle_zips")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--conflict", choices=["retire", "fail"], default="retire")
    args = ap.parse_args()
    root = find_root(Path(args.root))
    zip_dir = Path(args.zip_dir)
    if not zip_dir.is_absolute():
        zip_dir = root / zip_dir
    rc = import_bundle(root, zip_dir, args.apply, args.conflict)
    print("LIBRARY_IMPORT_REPORT=" + str(root / "uxb" / "dist" / "libraries" / "library_import_report.md"))
    print("APPLY=" + str(args.apply))
    return rc

if __name__ == "__main__":
    raise SystemExit(main())
