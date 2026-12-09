# Changelog

Notable project milestones. This is a manually maintained development log, not a complete commit history.

## 2026-12-09 — Interactive VMware prototype

- Reached a successful interactive login through the VMware graphical console.
- Enabled framebuffer and DRM support in the persistent kernel fragment:
  - FB and FB_CORE
  - SYSFB_SIMPLEFB
  - DRM_SIMPLEDRM
  - DRM_FBDEV_EMULATION
  - FRAMEBUFFER_CONSOLE
  - DRM_VMWGFX
- Confirmed the selected kernel symbols remained enabled after Buildroot kernel reconfiguration.
- Confirmed the KERN Core Flask application starts in the guest.
- Preserved a known-good VMDK outside the source repository.

## Earlier milestones

- Established UEFI/GRUB and Linux 6.6.164 boot.
- Implemented early SquashFS discovery and OverlayFS root creation.
- Reached BusyBox init using `switch_root`.
- Integrated Python KERN Core into the Buildroot image.
- Resolved Python zlib/runtime dependency issues.
