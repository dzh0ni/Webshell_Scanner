#!/usr/bin/env python3
#====================================================
#
#   SCRIPT:                     kdirb.py
#   DESCRIPTION:                Kali Dirb Wrapper
#   ORIGINAL BY:                dZh0ni
#   LAST UPDATED:               12-30-2026
#   CONTACT VIA TELEGRAM:       https://t.me/dZh0ni_Dev
#   OFFICIAL GITHUB:            https://github.com/dzh0ni/Webshell_Scanner
#
#   Wraps the native `dirb` binary (Kali Linux), parses its output
#   and adapts it into TWO separate report files:
#       - kdirb_directories.txt   (==> DIRECTORY:)
#       - kdirb_files.txt         (CODE:200)
#
#   v1.2:
#       + --recurse / -R   : run dirb on every discovered directory
#       + --depth N        : recursion depth (default 1)
#       + --raw            : dump raw dirb output to kdirb_raw.txt
#
#====================================================

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from urllib.parse import urlparse

from colorama import Fore, Style, init

init(autoreset=True)

# ─────────────────────────────────────────────
#  COLORES / ICONOS
# ─────────────────────────────────────────────
reset   = Style.RESET_ALL
bold    = Style.BRIGHT
red     = Fore.RED
green   = Fore.GREEN
yellow  = Fore.YELLOW
blue    = Fore.BLUE
magenta = Fore.MAGENTA
cyan    = Fore.CYAN
white   = Fore.WHITE

checkmark = f"{white}[{green}++{white}]{green}"
error     = f"{white}[{red}--{white}]{reset}"
info      = f"{white}[{yellow}**{white}]{white}"
warn      = f"{white}[{yellow}!!{white}]{yellow}"
process   = f"{white}[{magenta}>>{white}]{magenta}"
indicator = f"{red}==>{reset}"
bar       = f"{yellow}{'-' * 50}{reset}"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/122.0.0.0 Safari/537.36")

# ─────────────────────────────────────────────
#  UTILIDADES
# ─────────────────────────────────────────────
def normalize_url(url: str) -> str:
    if not url.startswith(("http://", "https://")):
        url = "http://" + url
    scheme, sep, rest = url.partition("://")
    rest = re.sub(r'/+', '/', rest)
    url = f"{scheme}{sep}{rest}"
    return url if url.endswith("/") else url + "/"

def dedupe(seq):
    return list(dict.fromkeys(seq))

def check_dirb():
    if shutil.which("dirb") is None:
        print(f"{error} 'dirb' not found. Install it with: "
              f"{green}sudo apt install -y dirb")
        sys.exit(1)

def extract_url(line):
    m = re.search(r'https?://\S+', line)
    return m.group() if m else None

# ─────────────────────────────────────────────
#  DIRB WRAPPER (un solo target)
# ─────────────────────────────────────────────
def run_dirb(url, wordlist=None, extra_args=None, timeout=None, verbose=False):
    cmd = ["dirb", url, "-a", UA]
    if wordlist:
        cmd.append(wordlist)
    if extra_args:
        cmd.extend(extra_args.split())

    if verbose:
        print(f"{info} {white}Command: {' '.join(cmd)}")

    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
    except FileNotFoundError:
        print(f"{error} Could not execute dirb.")
        return [], [], ""

    stdout_lines = []
    if proc.stdout:
        for line in proc.stdout:
            stdout_lines.append(line)
            if verbose:
                sys.stdout.write(f"{blue}   | {line}{reset}")
    stderr = proc.stderr.read() if proc.stderr else ""
    proc.wait(timeout=timeout)

    if proc.returncode != 0:
        print(f"{error} dirb exited with code {proc.returncode} on {url}")
        if stderr.strip():
            print(f"{red}{stderr.strip()}{reset}")
        return [], [], "".join(stdout_lines)

    stdout = "".join(stdout_lines)

    directories = [u for line in stdout.splitlines()
                   if '==> DIRECTORY:' in line
                   for u in [extract_url(line)] if u]
    files = [u for line in stdout.splitlines()
             if 'CODE:200' in line
             for u in [extract_url(line)] if u]

    return dedupe(directories), dedupe(files), stdout

# ─────────────────────────────────────────────
#  MOTOR DE RECURSIÓN
# ─────────────────────────────────────────────
def crawl(url, wordlist, extra_args, timeout, verbose, recurse, depth,
          raw_chunks):
    """BFS por niveles. Devuelve (directories, files, per_target)."""
    all_dirs, all_files = [], []
    per_target = {}   # {url: {"directories": [...], "files": [...]}}

    print(f"\n{process} {white}Launching dirb on {url}...")
    dirs, files, raw = run_dirb(url, wordlist, extra_args, timeout, verbose)

    all_dirs.extend(dirs)
    all_files.extend(files)
    per_target[url] = {"directories": dirs, "files": files}

    if raw:
        raw_chunks.append((url, raw))

    print(f"{checkmark} {url} → {len(dirs)} dirs, {len(files)} files.\n")

    if not recurse:
        return dedupe(all_dirs), dedupe(all_files), per_target

    # BFS por niveles
    current_level = dirs
    for level in range(1, depth + 1):
        if not current_level:
            break
        next_level = []
        print(f"{info} {white}Recursion level {level}/{depth} "
              f"({len(current_level)} targets){reset}\n")

        for d in current_level:
            print(f"{process} {white}Launching dirb on {d}...")
            sub_dirs, sub_files, raw = run_dirb(
                d, wordlist, extra_args, timeout, verbose
            )
            if raw:
                raw_chunks.append((d, raw))

            all_dirs.extend(sub_dirs)
            all_files.extend(sub_files)
            per_target[d] = {"directories": sub_dirs, "files": sub_files}
            next_level.extend(sub_dirs)

            print(f"{checkmark} {d} → {len(sub_dirs)} dirs, "
                  f"{len(sub_files)} files.\n")

        current_level = dedupe(next_level)

    return dedupe(all_dirs), dedupe(all_files), per_target

# ─────────────────────────────────────────────
#  GUARDADO
# ─────────────────────────────────────────────
def save_lines(items, path, strip_slash=True):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for item in items:
            out = item.rstrip("/") if strip_slash else item
            f.write(out + "\n")
    print(f"{checkmark} Saved {len(items)} entries → {path}")

def save_raw(raw_chunks, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for url, raw in raw_chunks:
            f.write("=" * 60 + "\n")
            f.write(f"  RAW OUTPUT — {url}\n")
            f.write("=" * 60 + "\n\n")
            f.write(raw if raw.endswith("\n") else raw + "\n")
            f.write("\n\n")
    print(f"{checkmark} Raw output saved → {path}")

def save_metadata(report, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("=" * 60 + "\n")
        f.write("  kdirb.py — Kali Dirb Wrapper Report\n")
        f.write("  By dZh0ni — github.com/dzh0ni/Webshell_Scanner\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"TARGET     : {report['target']}\n")
        f.write(f"WORDLIST   : {report['wordlist']}\n")
        f.write(f"RECURSE    : {report['recurse']} (depth {report['depth']})\n")
        f.write(f"START_TIME : {report['start_time']}\n")
        f.write(f"END_TIME   : {report['end_time']}\n")
        f.write(f"DURATION   : {report['duration']}\n")
        f.write(f"DIRS FOUND : {report['summary']['directories']}\n")
        f.write(f"FILES FOUND: {report['summary']['files']}\n")
        f.write(f"TARGETS    : {report['summary']['targets_scanned']}\n")
        f.write("\n" + "-" * 60 + "\n  PER-TARGET BREAKDOWN\n" + "-" * 60 + "\n\n")
        for t, data in report["per_target"].items():
            f.write(f"[{t}]\n")
            f.write(f"  directories: {len(data['directories'])}\n")
            for d in data["directories"]:
                f.write(f"    - {d}\n")
            f.write(f"  files: {len(data['files'])}\n")
            for fl in data["files"]:
                f.write(f"    - {fl}\n")
            f.write("\n")
    print(f"{checkmark} Metadata saved → {path}")

def save_json(report, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)
    print(f"{checkmark} JSON saved → {path}")

def build_report(url, directories, files, per_target, start, end,
                 wordlist, recurse, depth):
    return {
        "tool": "kdirb.py",
        "version": "1.2",
        "author": "dZh0ni",
        "github": "https://github.com/dzh0ni/Webshell_Scanner",
        "target": url,
        "wordlist": wordlist or "default",
        "recurse": recurse,
        "depth": depth,
        "start_time": start.strftime("%Y-%m-%d %H:%M:%S"),
        "end_time":   end.strftime("%Y-%m-%d %H:%M:%S"),
        "duration":   str(end - start),
        "summary": {
            "directories": len(directories),
            "files":       len(files),
            "targets_scanned": len(per_target),
        },
        "directories": directories,
        "files":       files,
        "per_target":  per_target,
    }

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="kdirb.py — Kali Dirb Wrapper by dZh0ni"
    )
    parser.add_argument("-u", "--url", required=True, help="Target URL")
    parser.add_argument("-w", "--wordlist", help="Custom dirb wordlist")
    parser.add_argument("--dirb-args", help="Extra args for dirb (e.g. '-S -r')")
    parser.add_argument("-T", "--timeout", type=int, default=None,
                        help="Timeout in seconds (per dirb run)")
    parser.add_argument("-o", "--outdir", default=".",
                        help="Output directory (default: current)")
    parser.add_argument("-R", "--recurse", action="store_true",
                        help="Run dirb on every discovered directory")
    parser.add_argument("-d", "--depth", type=int, default=1,
                        help="Recursion depth (default: 1)")
    parser.add_argument("--raw", action="store_true",
                        help="Dump raw dirb output to kdirb_raw.txt")
    parser.add_argument("-j", "--json", action="store_true",
                        help="Also export JSON report")
    parser.add_argument("-r", "--report", action="store_true",
                        help="Also export metadata summary report")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="Stream dirb output live")
    args = parser.parse_args()

    check_dirb()

    url   = normalize_url(args.url)
    start = datetime.now()

    print(f"\n{bar}")
    print(f"{bold}KDIRB v1.2 — Kali Dirb Wrapper{reset}")
    print(f"{bold}By dZh0ni{reset}")
    print(f"{bar}\n")
    print(f"START_TIME : {start.strftime('%a %b %d %H:%M:%S %Y')}")
    print(f"TARGET     : {url}")
    print(f"WORDLIST   : {args.wordlist or 'default'}")
    print(f"RECURSE    : {args.recurse} (depth {args.depth})")
    print(f"RAW DUMP   : {args.raw}")
    print(f"OUTPUT_DIR : {args.outdir}")
    print(f"{bar}\n")

    raw_chunks = []
    directories, files, per_target = crawl(
        url,
        wordlist=args.wordlist,
        extra_args=args.dirb_args,
        timeout=args.timeout,
        verbose=args.verbose,
        recurse=args.recurse,
        depth=args.depth,
        raw_chunks=raw_chunks,
    )

    end = datetime.now()

    # ── CONSOLA ──
    if directories:
        print(f"\n{info} {white}Directories found:{reset}\n")
        for d in directories:
            print(f"{cyan}{indicator} {d}{reset}")
    else:
        print(f"{error} No directories found.")

    if files:
        print(f"\n{info} {white}Files found (CODE:200):{reset}\n")
        for fl in files:
            print(f"{green}{indicator} {fl}{reset}")
    else:
        print(f"{error} No files found.")

    # ── DOS ARCHIVOS PRINCIPALES ──
    dirs_path  = os.path.join(args.outdir, "kdirb_directories.txt")
    files_path = os.path.join(args.outdir, "kdirb_files.txt")

    save_lines(directories, dirs_path)
    save_lines(files,       files_path)

    # ── EXTRAS OPCIONALES ──
    if args.raw:
        save_raw(raw_chunks, os.path.join(args.outdir, "kdirb_raw.txt"))

    report = build_report(url, directories, files, per_target, start, end,
                          args.wordlist, args.recurse, args.depth)

    if args.report:
        save_metadata(report, os.path.join(args.outdir, "kdirb_report.txt"))

    if args.json:
        save_json(report, os.path.join(args.outdir, "kdirb_report.json"))

    print(f"\n{bold}Directories:{reset} {len(directories)}")
    print(f"{bold}Files:{reset}       {len(files)}")
    print(f"{bold}Targets: {reset}    {len(per_target)}")
    print(f"{bold}END_TIME:{reset}    {end.strftime('%a %b %d %H:%M:%S %Y')}")
    print(f"{bold}DURATION:{reset}    {end - start}")
    print(f"\n{info} {white}GITHUB: {green}https://github.com/dzh0ni/Webshell_Scanner{reset}")
    print(f"\n{bar}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{error} KeyboardInterrupt: Operation cancelled. Exiting...")
        sys.exit(0)