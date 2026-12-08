#!/bin/sh
# POSIX shell: no bash, pip, model, credential, external installer, or curl|sh required.
set -u
umask 077
fail() { printf '%s\n' "$*" >&2; exit 1; }
usage() { printf '%s\n' 'Usage: sh run-linux.sh [--install] [--cross-check] [--verify-upstream] [--summary]' 'Default: offline Python audit + regression tests. --install: install missing OS tools.' '--cross-check: compile independent C oracle. --verify-upstream: fetch pinned source bytes over HTTPS.'; }
install=0; cross=0; online=0; summary=0
while [ "$#" -gt 0 ]; do
    case "$1" in
        --install) install=1;;
        --cross-check) cross=1;;
        --verify-upstream) online=1;;
        --summary) summary=1;;
        -h|--help) usage; exit 0;;
        *) usage >&2; fail "Unknown option: $1";;
    esac
    shift
done
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P) || fail 'Cannot resolve script directory'
cd "$root" || fail 'Cannot open audit directory'
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
has_python() { command -v python3 >/dev/null 2>&1 && python3 -I -c 'import sys, ssl, hashlib, csv, ast, fractions, statistics, unittest; sys.exit(sys.version_info < (3,9))' >/dev/null 2>&1; }
need_python=0; need_cc=0; need_ca=0
has_python || need_python=1
if [ "$cross" -eq 1 ] && ! command -v cc >/dev/null 2>&1; then need_cc=1; fi
if [ "$online" -eq 1 ] && [ "$need_python" -eq 0 ] && ! python3 -I -c 'import ssl,sys; sys.exit(not ssl.create_default_context().get_ca_certs())' >/dev/null 2>&1; then need_ca=1; fi
if [ "$need_python" -eq 1 ] && [ "$online" -eq 1 ]; then need_ca=1; fi
as_root() {
    if [ "$(id -u)" -eq 0 ]; then "$@"; elif command -v sudo >/dev/null 2>&1; then sudo -- "$@"; else fail 'Install packages with your administrator, then rerun without --install.'; fi
}
if [ "$need_python$need_cc$need_ca" != 000 ]; then
    [ "$install" -eq 1 ] || fail 'Missing Python >=3.9/SSL, C compiler, or CA bundle. Rerun with --install or install manually.'
    [ -r /etc/os-release ] || fail 'Unknown distribution; install Python 3.9+ and optional C compiler manually.'
    # os-release is a local distribution-controlled file, not remote content.
    . /etc/os-release
    family="${ID:-} ${ID_LIKE:-}"
    case " $family " in
        *' debian '*|*' ubuntu '*) mgr=apt; py=python3; cc_pkg=build-essential;;
        *' fedora '*|*' rhel '*|*' centos '*|*' rocky '*|*' almalinux '*) mgr=dnf; py=python3; cc_pkg='gcc glibc-devel';;
        *' arch '*|*' manjaro '*) mgr=pacman; py=python; cc_pkg='gcc glibc';;
        *' opensuse '*|*' opensuse-leap '*|*' opensuse-tumbleweed '*|*' suse '*|*' sles '*) mgr=zypper; py=python3; cc_pkg='gcc glibc-devel';;
        *' alpine '*) mgr=apk; py=python3; cc_pkg='build-base';;
        *) fail "Unsupported distribution ($family). Install prerequisites manually.";;
    esac
    # Only package names from fixed constants below; word splitting intentional for package lists.
    set --
    if [ "$need_python" -eq 1 ]; then set -- "$@" "$py"; fi
    if [ "$need_cc" -eq 1 ]; then for pkg in $cc_pkg; do set -- "$@" "$pkg"; done; fi
    if [ "$need_ca" -eq 1 ]; then set -- "$@" ca-certificates; fi
    printf 'Requested installation (%s): %s\n' "$mgr" "$*" >&2
    case "$mgr" in
        apt) as_root apt-get update >&2 || fail 'APT update failed'; as_root apt-get install "$@" >&2 || fail 'APT install failed';;
        dnf) as_root dnf install "$@" >&2 || fail 'DNF install failed';;
        pacman) # Never refresh the package DB without a system upgrade. Do not initiate one here.
            printf '%s\n' 'Arch: system and existing package database must be current. If stale, perform your normal full system upgrade separately.' >&2
            as_root pacman -S --needed "$@" >&2 || fail 'Pacman failed; update normally, then retry';;
        zypper) as_root zypper install "$@" >&2 || fail 'Zypper install failed';;
        apk) as_root apk add "$@" >&2 || fail 'APK install failed';;
    esac
fi
has_python || fail 'Python >=3.9 with SSL and required standard modules unavailable; install a supported Python 3 version.'
if [ "$cross" -eq 1 ]; then command -v cc >/dev/null 2>&1 || fail 'cc is unavailable'; fi
# Do not allow an inherited Python module search path or user-site dependencies.
python3 -E -s -B -m unittest discover -s tests -v || fail 'Regression tests failed'
if [ "$online" -eq 1 ]; then
    python3 -E -s -B verify_upstream.py >&2 || fail 'Upstream verification failed (offline audit remains available by omitting --verify-upstream)'
fi
set --
if [ "$cross" -eq 1 ]; then set -- "$@" --cross-check; fi
if [ "$summary" -eq 1 ]; then set -- "$@" --summary; fi
python3 -E -s -B audit.py "$@" || fail 'Audit or C cross-check failed'
