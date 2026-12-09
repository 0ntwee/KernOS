# Boot process

This document describes the boot path demonstrated by the current VMware prototype.

## Sequence

1. UEFI firmware starts GRUB.
2. GRUB loads `/bzImage` and `/rootfs.cpio.gz`.
3. Linux initializes hardware and unpacks the initramfs.
4. The initramfs `/init` script mounts the early virtual filesystems.
5. `/init` searches for the SquashFS partition, currently observed as `/dev/sda2` in the test VM.
6. The SquashFS image is mounted read-only.
7. A tmpfs-backed upper/work area is created.
8. OverlayFS is mounted as the new merged root at `/newroot`.
9. Required mounts are moved into the new root.
10. `switch_root` transfers control to `/sbin/init`.
11. BusyBox init processes `/etc/inittab` and runs `/etc/init.d/rcS`.
12. Service scripts start system logging, system settings, networking, scheduled tasks, KERN Core, and VMware support.
13. A getty provides an interactive login on `tty1`.

## Console parameters

The known-good intended ordering is:

```text
console=tty1 console=ttyS0,115200n8 loglevel=7 ignore_loglevel
```

The order matters when multiple `console=` devices are specified: the first console is the preferred system console for output routing. Keep the serial console configured for diagnostics.

The source GRUB file is:

`br2-external/board/kern/grub/grub.cfg`

Verify the generated EFI image and final disk image after each build; editing only the source file does not prove that the post-image pipeline copied it into every output artifact.

## Debugging

- Use the VMware console for interactive login.
- Use the serial COM log for early boot and kernel diagnostics.
- Preserve the complete boot log when investigating regressions.
- Do not remove serial console support merely because the graphical console works.
