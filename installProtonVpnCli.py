#!/usr/bin/env python3
"""Install Proton VPN CLI on Debian-based Slax Linux."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

REPO_DEB_URL = (
    "https://repo.protonvpn.com/debian/dists/stable/main/binary-all/"
    "protonvpn-stable-release_1.0.10_all.deb"
)
REPO_DEB_SHA256 = "c8a9fffb4ebdd63db08ce7f11c9b0ac394064ae6a210feb9ab63a0f7d8d060a7"


def run(
    cmd: list[str],
    *,
    env: dict[str, str] | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    print(f"+ {' '.join(cmd)}")
    return subprocess.run(cmd, env=env, text=True, check=check)


def check_prerequisites() -> None:
    if os.geteuid() != 0:
        sys.exit("Error: Run this script as root (e.g., su - or sudo python3 install_protonvpn_slax.py).")

    if shutil.which("apt-get") is None or shutil.which("dpkg") is None:
        sys.exit(
            "Error: 'apt-get' or 'dpkg' not found. This script targets Debian-based Slax builds."
        )


def download_file(url: str, dest: Path) -> None:
    print(f"Downloading {url} -> {dest}")
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Slax-ProtonVPN-Installer/1.0"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp, dest.open("wb") as out:
        shutil.copyfileobj(resp, out)

    if not dest.exists() or dest.stat().st_size == 0:
        sys.exit("Error: Downloaded package is empty.")


def verify_sha256(file_path: Path, expected: str) -> None:
    digest = hashlib.sha256(file_path.read_bytes()).hexdigest()
    if digest.lower() != expected.lower():
        sys.exit(
            f"Error: SHA-256 mismatch for {file_path.name}\n"
            f"  Expected: {expected}\n"
            f"  Got:      {digest}"
        )
    print(f"SHA-256 verified OK: {digest}")


def verify_install() -> None:
    result = subprocess.run(
        ["protonvpn", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0:
        print("Verified: 'protonvpn' CLI is installed and ready.")
    else:
        print("Warning: 'protonvpn --help' returned non-zero. Check output above for missing dependencies.")


def save_slax_module(module_path: Path, modules_dir: Path | None) -> None:
    savechanges = shutil.which("savechanges")
    if not savechanges:
        sys.exit("Error: 'savechanges' not found. Are you running on Slax?")

    module_path.parent.mkdir(parents=True, exist_ok=True)
    run([savechanges, str(module_path)])

    if modules_dir is not None:
        modules_dir.mkdir(parents=True, exist_ok=True)
        target = modules_dir / module_path.name
        shutil.copy2(module_path, target)
        print(f"Copied module to {target}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Install Proton VPN CLI on Debian-based Slax Linux."
    )
    parser.add_argument(
        "--with-gui",
        action="store_true",
        help="Install 'proton-vpn-gnome-desktop' (GUI + CLI) instead of only 'proton-vpn-cli'.",
    )
    parser.add_argument(
        "--skip-checksum",
        action="store_true",
        help="Skip SHA-256 verification of the repo release .deb package.",
    )
    parser.add_argument(
        "--save-module",
        type=Path,
        default=None,
        help="Optional path to save Slax overlay changes as an .sb module (e.g., /tmp/98-protonvpn.sb).",
    )
    parser.add_argument(
        "--copy-to-modules",
        type=Path,
        default=None,
        help="Optional Slax modules directory to copy the .sb file into (e.g., /slax/modules).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    check_prerequisites()

    package = "proton-vpn-gnome-desktop" if args.with_gui else "proton-vpn-cli"
    env = {**os.environ, "DEBIAN_FRONTEND": "noninteractive"}

    try:
        with tempfile.TemporaryDirectory() as tmp:
            deb_path = Path(tmp) / "protonvpn-stable-release.deb"
            download_file(REPO_DEB_URL, deb_path)
            if not args.skip_checksum:
                verify_sha256(deb_path, REPO_DEB_SHA256)
            run(["dpkg", "-i", str(deb_path)], env=env)

        run(["apt-get", "update"], env=env)
        run(["apt-get", "install", "-y", package], env=env)
    except subprocess.CalledProcessError as exc:
        sys.exit(f"Error: command failed with exit code {exc.returncode}: {' '.join(exc.cmd)}")
    except OSError as exc:
        sys.exit(f"Error: {exc}")

    verify_install()

    if args.save_module is not None:
        save_slax_module(args.save_module, args.copy_to_modules)
    elif args.copy_to_modules is not None:
        sys.exit("Error: --copy-to-modules needs --save-module as well.")

    print("Done. Sign in with: protonvpn signin")


if __name__ == "__main__":
    main()
