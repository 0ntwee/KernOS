# KernOS architecture

## Purpose

KernOS is an experimental x86_64 Linux-based system assembled with Buildroot. The current prototype emphasizes an immutable base system, an explicit early-boot transition, and a Python application layer.

## High-level component map

```text
UEFI firmware
    |
    v
GRUB
    |
    v
Linux kernel + initramfs
    |
    v
/init (early userspace)
    |-- mount proc, sysfs, devtmpfs
    |-- locate and mount SquashFS
    |-- create tmpfs upper/work
    |-- mount OverlayFS at /newroot
    |-- move runtime mounts
    v
switch_root
    |
    v
BusyBox init
    |
    v
/etc/init.d/rcS
    |-- system logging / sysctl
    |-- VMware support and networking
    |-- scheduled tasks
    |-- KERN Core
    v
KERN Core Python application / Flask
```

## Main layers

### Firmware and bootloader

The target VM boots through UEFI and GRUB. GRUB loads the kernel image and initramfs. The kernel command line includes serial logging and the local virtual terminal.

### Kernel

The current target is x86_64 Linux 6.6.164 with glibc userspace. Storage, PCI, ACPI, EFI, serial console, filesystem, and display options are built into the kernel rather than relying on early boot modules.

### Root filesystem

The base system is SquashFS and is mounted read-only. An OverlayFS layer provides a writable merged root. At the current milestone, its upper and work directories use tmpfs, so writes to the overlay are lost on reboot.

### Init and services

BusyBox init reads `/etc/inittab`, executes `/etc/init.d/rcS`, and starts service scripts. KERN Core is launched from its init script.

### Application layer

KERN Core is a Python application under `/opt/kern/core`. The current orchestrator exposes a Flask application on `127.0.0.1:8080` and uses SQLite at `/var/lib/kern/missions.db`.

## Design constraints

- Keep the base image immutable.
- Avoid duplicating OverlayFS setup in later init scripts; the early `/init` owns the root overlay transition.
- Keep serial logging available for diagnosis even when the local console works.
- Do not assume runtime data is persistent until a persistent upper/data partition is implemented and tested.

## Current architecture gaps

- Persistent storage layout and mount ordering are not finalized.
- The exact service dependency/order model is not yet formalized.
- The Flask development server is temporary.
- The security model and update mechanism are incomplete.
