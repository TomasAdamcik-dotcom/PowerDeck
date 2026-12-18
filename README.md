# PowerDeck

Linux workstation profiles for Ubuntu/GNOME. See [SPECIFICATION.md](SPECIFICATION.md).

![PowerDeck: RemoteWork active (framed, shown in the title bar), Rucksack selected](docs/screenshot.png)

*RemoteWork is the active profile (accent frame in the list, and under the name and version in the title bar), Rucksack is selected and its contents are shown. Rendered headless in a container, so values that need a desktop session or NetworkManager read “unknown”. Slovak UI: [docs/screenshot-sk.png](docs/screenshot-sk.png). History graph (made-up data): [docs/screenshot-history.png](docs/screenshot-history.png). Regenerate with `xvfb-run -a python3 scripts/screenshot.py docs/screenshot.png --active RemoteWork --select Rucksack --height 1000` (`LANGUAGE=sk` for the Slovak one, `--select RemoteWork --history` for the graph).*

See also [future_improvements.md](future_improvements.md) (how to work more efficiently next time).

## Status (v1.3 – in daily use on a ThinkPad T14s Gen 4)

Profiles for lid, auto-suspend, Wi‑Fi powersave, tethering priority, power mode, display timers/brightness/night light, Bluetooth, CPU limits and a temperature-regulated CPU power limit (Rucksack), whitelisted user-service tasks; thermal/battery guard that starts with the session (suspends on sustained overheating or at 15 % battery with the lid ignored, keeps RDP reachable); GTK4 app with profile editor, a history graph of CPU temperature, frequency and battery charge (7 days) and a top-bar icon; CLI; `.deb`, `.rpm` and Arch packages; optional profile switching without the admin password (padlock button in the title bar or `powerdeck no-password on`, see below). See [TODO.md](TODO.md) for what is left and the real-hardware checklist.

## Requirements and compatibility

Used daily on **Ubuntu 26.04 with GNOME** (ThinkPad T14s Gen 4, Intel) and tested in an Ubuntu VM. Desktops: **GNOME** (Ubuntu, Debian, Fedora, Manjaro, Zorin OS) and **Cinnamon** (Linux Mint; PowerDeck changes Cinnamon's own keys there, including its lid action). `powerdeck doctor` tells what works on a given system.

`scripts/compat-matrix.sh` checks other distributions in containers: tests, CLI plan, a real apply + restore of the desktop settings, headless GUI, install (`.deb` or `scripts/install.sh`), `powerdeck doctor` and removal without leftovers. It does not cover systemd/logind, pkexec, the lid or RDP, which need a real session. Result 2026-11-16 — all pass:

| Distribution | Install | Notes |
|---|---|---|
| Debian 13 (GNOME) | `.deb` | |
| Ubuntu 24.04+ / Zorin OS 18 (GNOME) | `.deb` | Zorin OS has no container image; checked on its base Ubuntu 24.04 with GNOME and Zorin's session name. Zorin OS 17 (Ubuntu 22.04) is too old (GTK 4.6, libadwaita 1.1) |
| Linux Mint 22 (Cinnamon) | `.deb` | Cinnamon keys for auto-suspend, screen blank/lock, night light and lid; remote desktop with xrdp (the guard's RDP restart on lid close is GNOME-only) |
| Fedora 45 (GNOME) | `.rpm` (or `scripts/install.sh`) | power mode through tuned-ppd's D-Bus API (Fedora has no `powerprofilesctl`) |
| Manjaro / Arch (GNOME) | PKGBUILD (or `scripts/install.sh`) | |

| Needs | For | Notes |
|---|---|---|
| systemd + logind, polkit (`pkexec`) | lid, suspend, admin changes | almost every distribution |
| NetworkManager | Wi‑Fi powersave, tethering | |
| power-profiles-daemon or tuned-ppd | power mode | |
| GNOME or Cinnamon | idle/lock/display settings, the guard's screensaver handling, top-bar icon (GNOME: AppIndicator extension) | desktop sharing (RDP) restart: GNOME only; on KDE/Xfce only lid, Wi‑Fi and power mode would work |
| Python 3.11+, GTK 4.10+, libadwaita 1.5+ | the app | Ubuntu 24.04+, Debian 13+, Fedora 40+, Mint 22+, Zorin OS 18 (not Debian 12, Zorin OS 17) |
| CPU | turbo: Intel and AMD; temperature regulation: RAPL power limits (Intel), otherwise the max-frequency cap | |

## Install and go

Download the package for your system from [Releases](https://github.com/TomasAdamcik-dotcom/PowerDeck/releases) and install it:

| System | Command |
|---|---|
| Ubuntu 24.04+, Zorin OS 18, Debian 13, Linux Mint 22 | `sudo apt install ./powerdeck_*_all.deb` |
| Fedora 45 | `sudo dnf install ./powerdeck-*.noarch.rpm` |
| Manjaro / Arch | `sudo pacman -U ./powerdeck-*-any.pkg.tar.zst` |

Then open **PowerDeck** from the app menu. That starts the thermal and battery guard right away; from the next login on, the guard and the top-bar icon start by themselves (the guard can be turned off with `systemctl --user mask powerdeck-guard`). The first lid or CPU change asks for the admin password (see below to skip it).

The top-bar icon on GNOME needs the AppIndicator extension: Ubuntu, Zorin OS and Mint have it already, the `.deb` and `.rpm` install it where it is missing (on Arch it is an optional dependency: `sudo pacman -S gnome-shell-extension-appindicator`). If it is installed but off, the window offers *Turn on*; an extension installed just now is only loaded after logging out and back in.

## Switch profiles without the admin password (optional, new in 1.1)

Changing the lid or CPU settings goes through a small root helper and asks for the admin password (polkit remembers it for a few minutes). If you switch profiles often, you can turn the prompt off with the padlock button in the window's title bar (next to the graph button; open padlock = no password; it explains the trade-off before asking for the password one last time), or from the command line:

```bash
powerdeck no-password on       # asks for the password one last time
powerdeck no-password status   # also shown by: powerdeck doctor
powerdeck no-password off      # ask again
```

`on` always asks for the password (even if you typed it a minute ago) and installs one polkit rule, `/etc/polkit-1/rules.d/49-powerdeck-no-password.rules`. It covers only PowerDeck's own action (`io.github.powerdeck.manage-power`: the lid drop-in, CPU turbo, the CPU frequency cap and the temperature regulation, each with fixed values) and only **administrators** (groups `sudo`, `wheel` or `admin`) **sitting at the computer** (an active local session). Over SSH, for other users or for anything else on the system the password is still asked. The trade-off: any program running under your account can then change these PowerDeck settings without asking, for example keep the laptop awake with the lid closed or cap the CPU; it cannot run anything else as root. Remote desktop viewers controlling your session count as sitting at the computer. Removing PowerDeck deletes the rule. It is off by default.

## Licence

GPL-3.0-or-later, see [LICENSE](LICENSE).

## Install admin helper (needed for lid settings)

```bash
sudo scripts/install-helper.sh            # remove with: sudo scripts/install-helper.sh --uninstall
```

Installs a root-owned `/usr/libexec/powerdeck-helper` and a polkit policy. The helper can only write/remove one logind drop-in with whitelisted values.

## Build a .deb

```bash
scripts/build-deb.sh && sudo apt install ./dist/powerdeck_*.deb   # installs app, helper, polkit policy, desktop entry
```

## Build a .rpm (Fedora) or an Arch/Manjaro package

```bash
scripts/build-rpm.sh && sudo dnf install ./dist/powerdeck-*.noarch.rpm      # Fedora (rpmbuild, else in a Fedora container)
scripts/build-arch.sh && sudo pacman -U ./dist/powerdeck-*-any.pkg.tar.zst  # Arch/Manjaro (makepkg, else in a container)
```

The spec is `packaging/rpm/powerdeck.spec`, the PKGBUILD `packaging/arch/`. Both install the same files as the `.deb` (`scripts/stage.sh`), and removing the package puts every setting back first, like the `.deb`. The PKGBUILD downloads the release tarball from GitHub; for a release replace `sha256sums=('SKIP')` with the tarball's sum.

## Install on other systems without a package

```bash
sudo scripts/install.sh                 # the same files as the .deb; run again to update
powerdeck doctor                        # what works on this system
sudo scripts/install.sh --uninstall     # restore settings, remove every installed file
```

Dependencies (Fedora): `python3-gobject gtk4 libadwaita NetworkManager polkit tuned-ppd` (or `power-profiles-daemon`); (Arch/Manjaro): `python-gobject python-cairo gtk4 libadwaita networkmanager polkit power-profiles-daemon`. The Python package goes into the system Python's site-packages; after a Python upgrade (e.g. 3.14 → 3.15) run `sudo scripts/install.sh` again.

## Uninstall

`sudo apt remove powerdeck` (or `sudo scripts/install-helper.sh --uninstall`) first puts every setting back the way it was before PowerDeck (`powerdeck reset-all` for each user), stops the guard, then removes the files.

## Run

```bash
sudo apt install python3-gi gir1.2-gtk-4.0 gir1.2-adw-1
python3 -m powerdeck.gtk_app        # GUI
python3 -m powerdeck.cli monitor --csv out.csv --duration 60   # temperature/frequency/load/power log
python3 -m powerdeck.cli list       # CLI: list | status | doctor | no-password on|off | plan NAME | apply NAME | restore | snapshot | guard
pytest                              # tests (fake system, no root needed)
```

## Develop in a container (no admin password)

```bash
scripts/dev-container.sh build   # once: Ubuntu 26.04 image with GTK, polkit, gsettings schemas
scripts/dev-container.sh all     # pytest, .deb build/install/remove, headless GUI screenshot (dist/)
scripts/dev-container.sh shell   # root shell inside the container
```

Rootless podman: the repository is mounted read-only, `/sys` is read-only and there is no network, so nothing on the host changes. The container cannot test what needs a real GNOME session or hardware (lid, screensaver/RDP, CPU limits, thermal, battery) – use a VM or the laptop for that.

## Test in a VM (GNOME, systemd, lid – no admin password)

```bash
scripts/dev-vm.sh create         # once: Ubuntu 26.04 cloud image + GNOME (~860 MB download, ~4 GB disk)
scripts/dev-vm.sh start          # headless QEMU/KVM in the background (needs the kvm group)
scripts/dev-vm.sh test           # copy the working tree, pytest, build + install the .deb in the VM
scripts/dev-vm.sh lid close      # simulated lid switch (uinput SW_LID); "lid open" also wakes it from suspend
scripts/dev-vm.sh ssh            # shell as "dev" (passwordless sudo and polkit – VM only)
scripts/dev-vm.sh stop
```

The VM runs a real GNOME 50 Wayland session (auto-login), logind, polkit and systemd user services, so `pkexec`, the lid drop-in, the guard service and `apt remove` can be tested end to end. Limits: QEMU's display is a `Virtual` connector, which GNOME treats as an external monitor – gsd-power then blocks the lid switch itself, so the "lid closed → screensaver → RDP drops" path only happens on a real laptop (stop GNOME with `sudo systemctl isolate multi-user.target` to test logind alone). No battery, turbo or real Wi-Fi. After a suspend/resume the virtio GPU can hang the guest when GNOME restarts; then `kill` QEMU (`~/.local/share/powerdeck-vm/qemu.pid`) and `start` again.

### Debian and Fedora VMs (system side, no desktop)

```bash
scripts/distro-vm.sh debian create      # or fedora: cloud image (checksum verified), packages, fake lid
scripts/distro-vm.sh debian test        # build + install the native package, then lid, pkexec, helper, power mode, guard, removal
scripts/distro-vm.sh debian ssh|stop|destroy
```

Headless, without GNOME, so logind acts on the lid itself. Result 2026-11-16 on Debian 13 and Fedora 45 – all pass: the lid suspends without PowerDeck and keeps the VM running with RemoteWork, the power mode changes (Fedora through tuned-ppd) and `restore` puts mode and lid back, the guard runs as a user service, and removing the package with a profile active restores everything and leaves no files. After a suspend the VM is booted again rather than woken (these guests reset themselves shortly after an S3 wake-up).

## Remote desktop with the lid closed

GNOME activates its screensaver when the lid closes (it does so instead of suspending, e.g. while an app such as Claude Desktop blocks suspend), and an active screensaver – locked or not – closes all **desktop sharing** RDP sessions and refuses new ones. Two ways around it:

- **Desktop sharing (your running session):** the `RemoteWork`, `Travel` and `Rucksack` profiles turn the screen lock and idle blanking off, and the guard dismisses the screensaver the moment it appears. The guard must run: the packages start it with every graphical session and opening PowerDeck starts it too (`powerdeck doctor` tells whether it runs); from the repository: `python3 -m powerdeck.cli guard`. The RDP connection still drops once when the lid closes, but you can reconnect right away. While one of these profiles is active, anyone who opens the lid gets an unlocked desktop.
- **Desktop sharing is the tested way** (Ubuntu 26.04, ThinkPad T14s, 2026-11-16): connecting with the lid closed works and holds; a running connection drops once when the lid closes and reconnecting works right away. Gnome-shell closes the connection about 2 s before it reports the screensaver, so the guard can only recover, not prevent that drop.
- **Remote Login** (a separate headless GNOME session, *Settings → System → Remote Desktop → Remote Login*, port 3389) would not depend on the lid at all, but on that laptop it never got past a black screen: after the RDP login, the GDM login screen's handover service needs 32–35 s to start and the system daemon gives up after 30 s ("Aborting handover"; see [Launchpad #2141992](https://bugs.launchpad.net/ubuntu/+source/gnome-remote-desktop/+bug/2141992)). Every failed attempt also leaves a login screen running (about 0.8 GB RAM each) until Remote Login is turned off. `powerdeck status` shows `remote_login: enabled/disabled` (read from the system unit, without a password prompt).

The window shows what a profile changes before you click *Apply*; *Apply* and the top-bar menu switch at once, while `powerdeck apply` shows the exact diff and asks first (`powerdeck plan NAME` only shows it). Every apply writes a backup to `~/.local/state/powerdeck/backups/` first, and `restore` undoes it.
