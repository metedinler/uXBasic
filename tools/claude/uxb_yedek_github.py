#!/usr/bin/env python3
"""uXBasic yerel calisma kopyasinin GitHub yedegi (Claude'un kendi kolu).

Ne yapar:
  * Asil dala, asil indekse ve calisma dosyalarina DOKUNMAZ (gecici GIT_INDEX_FILE).
  * Yedek dali (varsayilan yedek/claude-yerel) uzerine yeni bir commit ekler:
    tabanin agaci + secili kok klasorlerdeki degisen/yeni/silinen dosyalar.
  * Buyuk ucuncu parti klasorlerini, derleme ciktilarini ve ikili dosyalari almaz.
  * Gizli anahtar desenlerini [GIZLI-SILINDI] ile degistirir (yerel dosya degismez).
  * --gonder verilirse dali origin'e (zorlamasiz) gonderir.

Kullanim:
  python tools/claude/uxb_yedek_github.py --kok <uxb klasoru> [--dal yedek/claude-yerel]
         [--taban <commit>] [--mesaj "..."] [--gonder] [--kuru] [--genis]
  --kuru : yalniz ne yedeklenecegini ve tarama sonucunu yazar, commit olusturmaz.
  Varsayilan (Mete 2026-12-30): yalniz DEGISEN dosyalar gider; izlenen kokler KOKLER + GENIS_KOKLER.
  --genis: ayrica .gitignore'un gizledigi dosyalari da toplu tarar (yalniz Mete isterse; ilk genis yedek 83a97dbf).
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

KOKLER = ["src", "runtime", "native", "tools", "tests", "xtestx", "include", "docs", "doc",
          "ai_koordinasyon", "i18n", "config", "examples", "libs", "manifests"]
# --genis: kaynak niteligindeki ek kok klasorler (eski kopyalar uxb/, tekdosyaklsoru/ ve derleme ciktilari haric)
GENIS_KOKLER = ["libsx", "tool_py", "compiler", "interop", "spec", "snippets", "vscode-extension", "extras",
                ".github", "planyap", "patches", "uxotcc_dual_target", "uxr_runner_package",
                "UXB_010_UXPYTHON_SYSTEM", "frontend", "ide", "products", "distribution", ".claude"]
DISLA = re.compile(
    r"^tools/(third_party|FreeBASIC-[^/]*|wabt|uxotcc_final_release/build)/"
    r"|/(out|__pycache__|node_modules|obj)/"
    r"|(^|/)~\$"
    r"|\.(exe|o|obj|dll|a|lib|pdb|ilk|zip|rar|7z|gz|tar|onnx|gguf|bin|pyc)$",
    re.IGNORECASE)
AZAMI_BOYUT = 20 * 1024 * 1024
GIZLI = re.compile(
    rb"(sk-(?:proj-|ant-)?[A-Za-z0-9_\-]{20,}"
    rb"|AIza[0-9A-Za-z_\-]{30,}"
    rb"|AQ\.[A-Za-z0-9_\-]{20,}"
    rb"|gh[pousr]_[A-Za-z0-9]{30,}"
    rb"|github_pat_[A-Za-z0-9_]{30,}"
    rb"|gsk_[A-Za-z0-9]{30,}"
    rb"|xox[abprs]-[A-Za-z0-9\-]{10,}"
    rb"|-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----)")
YER = b"[GIZLI-SILINDI]"
GIT = os.environ.get("UXB_GIT") or next((c for c in [os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "MinGit", "cmd", "git.exe")] if os.path.isfile(c)), "git")


def git(args, kok, env=None, girdi=None, metin=True):
    r = subprocess.run([GIT] + args, cwd=kok, env=env, input=girdi,
                       capture_output=True, text=metin)
    if r.returncode != 0:
        raise SystemExit("git %s basarisiz: %s" % (" ".join(args[:3]), r.stderr))
    return r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kok", required=True)
    ap.add_argument("--dal", default="yedek/claude-yerel")
    ap.add_argument("--taban", default="")
    ap.add_argument("--mesaj", default="")
    ap.add_argument("--gonder", action="store_true")
    ap.add_argument("--kuru", action="store_true")
    ap.add_argument("--genis", action="store_true")
    a = ap.parse_args()
    kok = os.path.abspath(a.kok)

    taban = a.taban
    if not taban:
        uzak = subprocess.run([GIT, "ls-remote", "origin", "refs/heads/" + a.dal], cwd=kok,
                              capture_output=True, text=True).stdout.split()
        if uzak:
            taban = uzak[0]
            subprocess.run([GIT, "fetch", "-q", "origin", a.dal], cwd=kok)
        else:
            raise SystemExit("uzak dal yok; ilk yedek icin --taban verin")
    print("taban:", taban[:10], " dal:", a.dal)

    # Aday dosyalar: tabana gore degisen/yeni/silinen (yalniz secili kokler).
    kokler = KOKLER + GENIS_KOKLER
    var = [k for k in kokler if os.path.isdir(os.path.join(kok, k))]
    fark = git(["diff", "--name-only", "--no-renames", taban, "--"] + var, kok).splitlines()
    yeni = git(["ls-files", "-o", "--exclude-standard", "--"] + var, kok).splitlines()
    gizli_yeni = []
    if a.genis:
        gizli_yeni = git(["ls-files", "-o", "-i", "--exclude-standard", "--"] + var, kok).splitlines()
        # tabanda olup degismeyenleri ayirmak icin: hash-object farki pahali; yalniz tabanda OLMAYAN ya da farkli olanlar
        tabanda = set(git(["ls-tree", "-r", "--name-only", taban, "--"] + var, kok).splitlines())
        gizli_yeni = [p for p in gizli_yeni if p not in tabanda] + [p for p in gizli_yeni if p in tabanda]
    print("kokler:", len(var), " .gitignore ile gizli aday:", len(gizli_yeni))
    adaylar = sorted(set(fark) | set(yeni) | set(gizli_yeni))
    al, sil, atlanan = [], [], 0
    for p in adaylar:
        if DISLA.search(p):
            atlanan += 1
            continue
        tam = os.path.join(kok, p)
        if not os.path.exists(tam):
            sil.append(p)
        elif os.path.isfile(tam):
            if os.path.getsize(tam) > AZAMI_BOYUT or (".claude/" in p and ("settings.local" in p or "/projects/" in p)):
                atlanan += 1
                continue
            al.append(p)
    print("yedeklenecek: %d dosya, silinecek: %d, disarida birakilan: %d" % (len(al), len(sil), atlanan))

    indeks = os.path.join(tempfile.gettempdir(), "uxb_yedek_indeks_%d" % os.getpid())
    env = dict(os.environ, GIT_INDEX_FILE=indeks)
    try:
        git(["read-tree", taban], kok, env)
        temiz = 0
        satirlar = []
        temiz_yollar = []
        for p in al:
            veri = open(os.path.join(kok, p), "rb").read()
            yeni_veri, n = GIZLI.subn(YER, veri)
            if n:
                temiz += n
                print("  gizli anahtar ayiklandi (%d): %s" % (n, p))
                sha = subprocess.run([GIT, "hash-object", "-w", "--stdin"], cwd=kok, input=yeni_veri,
                                     capture_output=True).stdout.decode().strip()
                satirlar.append("100644 %s\t%s" % (sha, p))
            else:
                temiz_yollar.append(p)
        if temiz_yollar:
            # Gizli icermeyenler tek cagrida: dosyalar diskteki baytlariyla (donusumsuz) nesne olur.
            r = subprocess.run([GIT, "hash-object", "-w", "--no-filters", "--stdin-paths"], cwd=kok,
                               input=("\n".join(temiz_yollar) + "\n").encode("utf-8"), capture_output=True)
            shas = r.stdout.decode().split()
            if r.returncode != 0 or len(shas) != len(temiz_yollar):
                raise SystemExit("hash-object: " + r.stderr.decode("utf-8", "replace"))
            satirlar += ["100644 %s\t%s" % (s, p) for s, p in zip(shas, temiz_yollar)]
        for p in sil:
            satirlar.append("0 %s\t%s" % ("0" * 40, p))
        if satirlar:
            # -z ve ikili kip: Windows'ta metin kipi \n'i \r\n yapar, git yolu "...\r" sanip yok sayar.
            r = subprocess.run([GIT, "update-index", "-z", "--index-info"], cwd=kok, env=env,
                               input=("\0".join(satirlar) + "\0").encode("utf-8"), capture_output=True)
            if r.returncode != 0 or r.stderr.strip():
                raise SystemExit("update-index: " + r.stderr.decode("utf-8", "replace"))
        agac = git(["write-tree"], kok, env).strip()
        if agac == git(["rev-parse", taban + "^{tree}"], kok).strip():
            print("degisiklik yok; yeni commit gerekmez")
            return 0
        print("gizli desen sayisi:", temiz)
        if a.kuru:
            print("--kuru: commit olusturulmadi")
            return 0
        mesaj = a.mesaj or "Back up Claude's local uXBasic tree"
        mesaj += "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
        c = subprocess.run([GIT, "commit-tree", agac, "-p", taban], cwd=kok, env=env, input=mesaj.encode("utf-8"), capture_output=True).stdout.decode().strip()
        print("commit:", c[:10])
        if a.gonder:
            r = subprocess.run([GIT, "push", "origin", "%s:refs/heads/%s" % (c, a.dal)], cwd=kok,
                               capture_output=True, text=True)
            print(r.stdout + r.stderr)
            if r.returncode != 0:
                return 1
        return 0
    finally:
        if os.path.exists(indeks):
            os.unlink(indeks)


if __name__ == "__main__":
    sys.exit(main())
