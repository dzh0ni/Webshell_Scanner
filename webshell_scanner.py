#!/usr/bin/env python3
#====================================================
#
#   SCRIPT:               Webshell Scanner (Unified)
#   ORIGINAL BY:          dZh0ni
#   UNIFIED + FIXED BY:   dZh0ni
#   LAST UPDATED:         12-30-2026
#   GITHUB:               https://github.com/dzh0ni/Webshell_Scanner
#
#   v2.0 - Unified dirb_script.py + webshell_scanner.py into one tool.
#   v2.0.1 - Bug fixes (normalize_url, soft-404 cache, output dirs, stats).
#   v2.0.2 - Added --cookies and --proxy (reusable requests.Session,
#            keep-alive + connection reuse for faster scanning).
#
#   ── EJEMPLOS (target: ColdBox / HTB) ────────────────────────────────
#
#   Escaneo básico:
#     python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt
#
#   Con directorios de kdirb:
#     python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt
#
#   Con dirb integrado:
#     python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt --dirb
#
#   Salida JSON + verbose:
#     python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt -o results.json -f json -v
#
#   Con proxy (Burp) + cookies:
#     python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt --proxy http://127.0.0.1:8080 --cookies "session=abc123"
#
#   Pipeline kdirb → scanner (una línea):
#     python3 kdirb.py -u http://192.168.101.129/ -R -d 2 -j && python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt -o results.json -f json
#
#====================================================

import argparse
import csv
import json
import os
import random
import re
import string
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from urllib.parse import urljoin, urlparse

import requests
from colorama import Fore, Style, init
from tqdm import tqdm

# ─────────────────────────────────────────────
#  COLORAMA (compatibilidad Windows/Linux/macOS)
# ─────────────────────────────────────────────
init(autoreset=True)

# ─────────────────────────────────────────────
#  COLORES / ICONOS
# ─────────────────────────────────────────────
reset = Style.RESET_ALL
bold  = Style.BRIGHT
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
process   = f"{white}[{magenta}>>{white}]{magenta}"
indicator = f"{red}==>{reset}"
bar       = f"{yellow}{'-' * 45}{reset}"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/122.0.0.0 Safari/537.36"
}

# Cache global de firmas soft-404 (una por host)
_SOFT404_CACHE = {}

# ─────────────────────────────────────────────
#  UTILIDADES
# ─────────────────────────────────────────────
def validate_file(path, label):
    if not os.path.isfile(path):
        print(f"{error} {label} not found: {path}")
        sys.exit(1)

def load_lines(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return [l.strip() for l in f if l.strip()]

def normalize_url(url):
    if not url:
        return url
    if not url.startswith(("http://", "https://")):
        url = "http://" + url
    scheme, sep, rest = url.partition("://")
    rest = re.sub(r'/+', '/', rest)
    url = f"{scheme}{sep}{rest}"
    return url if url.endswith("/") else url + "/"

def relative_to(url, base):
    base_path = urlparse(base).path.rstrip("/")
    path = urlparse(url).path
    if base_path and path.startswith(base_path):
        path = path[len(base_path):]
    return path.strip("/")

def dedupe(seq):
    return list(dict.fromkeys(seq))

def is_valid_http_url(url):
    return bool(re.match(r'^https?://', url))

def build_session(cookies=None, proxy=None):
    """Crea una requests.Session reutilizable (keep-alive + cookies + proxy)."""
    session = requests.Session()
    session.headers.update(HEADERS)
    if cookies:
        session.headers["Cookie"] = cookies
    if proxy:
        session.proxies = {"http": proxy, "https": proxy}
    return session

# ─────────────────────────────────────────────
#  FASE 1 — DIRB
# ─────────────────────────────────────────────
def run_dirb(url, wordlist=None, extra_args=None, verbose=False):
    print(f"\n{process} {white}Running Dirb on {url}...")

    if not is_valid_http_url(url):
        print(f"{error} Invalid URL for dirb: {url}")
        return [], []

    cmd = ["dirb", url, "-a", HEADERS["User-Agent"]]
    if wordlist:
        cmd.append(wordlist)
    if extra_args:
        cmd.extend(extra_args.split())

    if verbose:
        print(f"{info} {white}Command: {' '.join(cmd)}")

    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)
    except FileNotFoundError:
        print(f"{error} Dirb is not installed. Run: sudo apt install -y dirb")
        return [], []

    try:
        stdout, stderr = proc.communicate()
    except KeyboardInterrupt:
        proc.terminate()
        print(f"\n{error} Dirb cancelled by user.")
        sys.exit(0)

    if proc.returncode != 0:
        print(f"{error} Dirb failed:\n{stderr}")
        return [], []

    def extract(line):
        m = re.search(r'https?://\S+', line)
        return m.group() if m else None

    directories = [u for line in stdout.splitlines()
                   if '==> DIRECTORY:' in line
                   for u in [extract(line)] if u]
    files = [u for line in stdout.splitlines()
             if 'CODE:200' in line
             for u in [extract(line)] if u]

    print(f"{checkmark} Dirb finished — {len(directories)} dirs, {len(files)} files.\n")
    return dedupe(directories), dedupe(files)

# ─────────────────────────────────────────────
#  FASE 2 — ESCANEO
# ─────────────────────────────────────────────
def get_soft404_signature(session, base_url, timeout):
    if base_url in _SOFT404_CACHE:
        return _SOFT404_CACHE[base_url]

    rand = "".join(random.choices(string.ascii_lowercase, k=12))
    try:
        r = session.get(urljoin(base_url, rand), timeout=timeout)
        sig = (r.status_code, len(r.content))
    except requests.RequestException:
        sig = None

    _SOFT404_CACHE[base_url] = sig
    return sig

def check_shell(session, base_url, shell_name, timeout, verify_404=True):
    target = urljoin(base_url, shell_name)
    try:
        r = session.get(target, timeout=timeout, allow_redirects=True)
        if r.status_code != 200:
            return None

        if verify_404:
            sig = get_soft404_signature(session, base_url, timeout)
            if sig and r.status_code == sig[0] and abs(len(r.content) - sig[1]) < 50:
                return None

        return target
    except requests.RequestException:
        return None

def scan_directory(session, base_url, directory, shells, timeout):
    found = []
    directory = directory.strip("/")
    if not directory:
        return found

    dir_url = urljoin(base_url, directory + "/")
    try:
        r = session.get(dir_url, timeout=timeout)
        if r.status_code == 200:
            content = r.text
            for shell in shells:
                if shell in content:
                    found.append(urljoin(dir_url, shell))
    except requests.RequestException:
        pass
    return found

# ─────────────────────────────────────────────
#  SALIDA
# ─────────────────────────────────────────────
def save_output(path, fmt, shells_found, dirs_found, files_found, stats):
    out_dir = os.path.dirname(path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    if fmt == "json":
        with open(path, "w", encoding="utf-8") as f:
            json.dump({
                "shells": shells_found,
                "directories": dirs_found,
                "files": files_found,
                "stats": stats
            }, f, indent=2)
    elif fmt == "csv":
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["type", "url"])
            for s in shells_found: w.writerow(["shell", s])
            for d in dirs_found:   w.writerow(["directory", d])
            for fl in files_found: w.writerow(["file", fl])
    else:  # txt
        with open(path, "w", encoding="utf-8") as f:
            f.write("# SHELLS\n")
            f.write("\n".join(shells_found) + "\n")
            if dirs_found:
                f.write("\n# DIRECTORIES\n")
                f.write("\n".join(dirs_found) + "\n")
            if files_found:
                f.write("\n# FILES\n")
                f.write("\n".join(files_found) + "\n")
    print(f"{checkmark} Output saved to {path} ({fmt})")

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Webshell Scanner (Unified)")
    parser.add_argument("-u", "--url", required=True, help="Target URL")
    parser.add_argument("-s", "--shell", required=True, help="Shell list file")
    parser.add_argument("-d", "--directories", help="Directories file (optional)")
    parser.add_argument("--dirb", action="store_true",
                        help="Run Dirb first to discover directories")
    parser.add_argument("--dirb-wordlist", help="Custom wordlist for Dirb")
    parser.add_argument("--dirb-args", help="Extra args for dirb (e.g. '-S -r')")
    parser.add_argument("-t", "--threads", type=int, default=10,
                        help="Number of concurrent threads (default: 10)")
    parser.add_argument("-T", "--timeout", type=int, default=5,
                        help="Request timeout in seconds (default: 5)")
    parser.add_argument("-o", "--output", help="Output file")
    parser.add_argument("-f", "--format", choices=["txt", "json", "csv"],
                        default="txt", help="Output format (default: txt)")
    parser.add_argument("--no-verify", action="store_true",
                        help="Skip soft-404 verification")
    parser.add_argument("--cookies", help="Cookies header (e.g. 'session=abc; auth=1')")
    parser.add_argument("--proxy", help="Proxy URL (e.g. http://127.0.0.1:8080)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="Verbose output")
    args = parser.parse_args()

    if args.threads < 1:
        parser.error("Threads must be >= 1")
    if args.timeout < 1:
        parser.error("Timeout must be >= 1")

    validate_file(args.shell, "Shell list")
    if args.directories:
        validate_file(args.directories, "Directories file")

    # ✅ Normalizar la URL base UNA sola vez, al arrancar
    args.url = normalize_url(args.url)

    # ✅ Sesión HTTP reutilizable (keep-alive + cookies + proxy)
    session = build_session(cookies=args.cookies, proxy=args.proxy)

    start = datetime.now()
    print(f"\n{bar}")
    print(f"{bold}WEBSHELL SCANNER v2.0.2 (Unified){reset}")
    print(f"{bold}By dZh0ni | Unified by dZh0ni{reset}")
    print(f"{bar}\n")
    print(f"START_TIME:      {start.strftime('%a %b %d %H:%M:%S %Y')}")
    print(f"BASE_URL:        {args.url}")
    print(f"SHELL_LIST_FILE: {args.shell}")
    print(f"DIRB:            {'enabled' if args.dirb else 'disabled'}")
    print(f"THREADS:         {args.threads}")
    print(f"TIMEOUT:         {args.timeout}s")
    print(f"COOKIES:         {'set' if args.cookies else 'none'}")
    print(f"PROXY:           {args.proxy or 'none'}")
    print(f"{bar}\n")

    shells = load_lines(args.shell)

    # ── FASE 1: Dirb (opcional)
    dirb_dirs, dirb_files = [], []
    if args.dirb:
        dirb_dirs, dirb_files = run_dirb(
            args.url,
            wordlist=args.dirb_wordlist,
            extra_args=args.dirb_args,
            verbose=args.verbose
        )

    # ── Recolectar directorios
    directories = []
    if args.directories:
        directories.extend(load_lines(args.directories))
    directories.extend([relative_to(d, args.url) for d in dirb_dirs])
    directories = dedupe([d.strip("/") for d in directories if d and d.strip("/")])

    # ── FASE 2a: escaneo directo de shells
    found_shells = []
    print(f"{process} {white}Scanning {len(shells)} shells "
          f"with {args.threads} threads...\n")
    with ThreadPoolExecutor(max_workers=args.threads) as ex:
        futures = {ex.submit(check_shell, session, args.url, s, args.timeout,
                             not args.no_verify): s for s in shells}
        for fut in tqdm(as_completed(futures), total=len(futures),
                        desc="Scanning shells", unit="shell"):
            res = fut.result()
            if res:
                found_shells.append(res)
                if args.verbose:
                    print(f"{process} {white}{res}{reset}")

    # ── FASE 2b: escaneo de directorios (threading REAL)
    if directories:
        print(f"\n{process} {white}Scanning {len(directories)} directories...\n")
        with ThreadPoolExecutor(max_workers=args.threads) as ex:
            futures = [ex.submit(scan_directory, session, args.url, d,
                                 shells, args.timeout)
                       for d in directories]
            for fut in tqdm(as_completed(futures), total=len(futures),
                            desc="Scanning dirs", unit="dir"):
                found_shells.extend(fut.result())

    found_shells = dedupe([normalize_url(s) for s in found_shells])

    # ── REPORTE
    end = datetime.now()
    print(f"\n{bar}")
    print(f"\n{bold}Found Shells:{reset}\n")
    if found_shells:
        for path in found_shells:
            print(f"{green}{indicator} {path}{reset}")
    else:
        print(f"{yellow}{indicator} No shells found.{reset}")

    if dirb_dirs:
        print(f"\n{bold}Directories discovered (Dirb):{reset}\n")
        for d in dirb_dirs:
            print(f"{cyan}{indicator} {d}{reset}")

    direct_hits = [s for s in found_shells
                   if any(sh in s for sh in shells)]

    stats = {
        "total_shells": len(shells),
        "found": len(found_shells),
        "found_from_list": len(direct_hits),
        "not_found": max(0, len(shells) - len(direct_hits)),
        "directories_scanned": len(directories),
        "duration_seconds": (end - start).total_seconds()
    }

    print(f"\n{bold}Total shells in list:{reset} {stats['total_shells']}")
    print(f"{bold}Possible shells found:{reset} {stats['found']}")
    print(f"{bold}Shells not found:{reset} {stats['not_found']}")
    print(f"{bold}Directories scanned:{reset} {stats['directories_scanned']}")
    print(f"{bold}END_TIME:{reset} {end.strftime('%a %b %d %H:%M:%S %Y')}")
    print(f"{bold}DURATION:{reset} {end - start}")
    print(f"\n{info} {white}GITHUB: {green}https://github.com/dzh0ni/Webshell_Scanner{reset}")
    print(f"\n{bar}")

    if args.output:
        save_output(args.output, args.format, found_shells,
                    dirb_dirs, dirb_files, stats)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{error} KeyboardInterrupt: Operation cancelled. Exiting...")
        sys.exit(0)