# Project status and verification ledger

Last updated: 2026-12-09

This file separates demonstrated behavior from planned or unverified behavior.

## Confirmed in the development VM

- UEFI/GRUB boot path works.
- Linux 6.6.164 starts.
- Initramfs `/init` runs.
- SquashFS was found on `/dev/sda2` in the tested VM.
- OverlayFS root is mounted and `switch_root` succeeds.
- BusyBox init starts.
- KERN Core Python application starts and Flask reports listening on `127.0.0.1:8080`.
- Interactive login through VMware's local console works.
- The project kernel fragment is applied by Buildroot.
- Display-related Kconfig symbols were verified as enabled after kernel reconfiguration.

## Configuration selected but runtime details still to verify

- Runtime binding and successful use of `vmwgfx`.
- Exact framebuffer device and fbcon registration.
- Repeated boot/reboot stability after the latest GRUB console ordering change.
- Whether generated EFI and final disk image consistently contain the source GRUB configuration.

## Known limitations

- OverlayFS upper/work are tmpfs-backed and volatile.
- `/var/lib/kern/missions.db` is therefore not yet guaranteed to persist.
- Flask development server is not production-ready.
- VMware Tools previously emitted a command-line parsing warning (`Missing argument for -b`); its impact has not been fully investigated.
- Full reproducibility from a clean clone has not yet been demonstrated.
- License choice is pending.

## Update rule

When a behavior is tested, record the test date, image/source revision, and result. Move an item into the confirmed section only after direct verification.
