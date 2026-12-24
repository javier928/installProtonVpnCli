# installProtonVpnCli

This .tar file contains scripts to install Proton VPN Cli in Debian based Linux and it also contains Python scripts to install the Opera browser and the Chrome browser in Linux.

## Download and extract

```bash
wget https://raw.githubusercontent.com/javier928/installProtonVpnCli/main/installProtonVpnCli.tar
tar -xf installProtonVpnCli.tar
```

## Install Proton VPN CLI

Run as root on Debian-based Linux (Slax or Kali):

```bash
sudo python3 installProtonVpnCli.py
```

This downloads the official Proton VPN repository package
(`protonvpn-stable-release_1.0.10_all.deb`), verifies its SHA-256 checksum,
installs it with `dpkg`, runs `apt-get update`, and installs
`proton-vpn-cli`.

## Options

```bash
python3 installProtonVpnCli.py --help
sudo python3 installProtonVpnCli.py --with-gui
sudo python3 installProtonVpnCli.py --skip-checksum
sudo python3 installProtonVpnCli.py --save-module /tmp/98-protonvpn.sb --copy-to-modules /slax/modules
```

- `--with-gui` installs `proton-vpn-gnome-desktop` (GUI + CLI) instead of only the CLI.
- `--skip-checksum` skips SHA-256 verification of the repository package.
- `--save-module PATH` saves Slax overlay changes as an `.sb` module.
- `--copy-to-modules DIR` copies that `.sb` module into a Slax modules directory.

## After installing

Sign in with:

```bash
protonvpn signin
```

## Connect, disconnect and connect again

Connect to the fastest server available on your plan:

```bash
protonvpn connect
```

Or connect to a specific country (for example the USA, which has free Proton VPN servers):

```bash
protonvpn connect --country US
```

Disconnect after use:

```bash
protonvpn disconnect
```

You stay signed in after disconnecting, so to connect again later just run:

```bash
protonvpn connect
```

If other people use the computer, sign out completely after disconnecting:

```bash
protonvpn signout
```

Then sign in again before connecting:

```bash
protonvpn signin
protonvpn connect
```

## Reminder

Chrome or Chromium work best with Proton VPN, because the VPN works at system level, not inside the browser.

Opera has its own built-in "VPN" (really a proxy). If both are on, traffic can go through Opera's proxy instead, which can slow it down or confuse which country you are in. Best: use Chromium (lighter, open source) or Chrome, and leave Opera's built-in VPN <mark>off</mark> if you use Opera with Proton VPN.
