# KernOS

**KernOS** is an experimental x86_64 Linux-based operating-system project built with Buildroot. Its current design combines a read-only SquashFS system image, an early OverlayFS root, BusyBox init, and Python-based KERN Core services.

> **Project status:** experimental prototype. A successful interactive boot in VMware has been reached. This is not yet a production-ready operating system.

## Current milestone

As of 2026-12-09, the project has demonstrated:

- UEFI boot through GRUB.
- Linux kernel 6.6.164 booting in VMware.
- Initramfs execution and discovery of the SquashFS system partition.
- OverlayFS root creation and `switch_root`.
- BusyBox init and the SysV-style `/etc/init.d/rcS` sequence.
- KERN Core Python application starting with Flask.
- Interactive local console in the VMware guest.

The current graphics configuration enables SimpleDRM, framebuffer console support, and the VMware DRM driver. The persistent Buildroot kernel fragment is `br2-external/board/kern/linux.config`.

## Design goals

- Keep the base operating system image immutable and reproducible.
- Separate the read-only system from writable runtime state.
- Keep the boot process small, explicit, and diagnosable.
- Make KERN Core independently manageable and observable.
- Improve persistence, security, and fault recovery incrementally.
- Preserve clear build instructions and architecture records.

The project is intended for legitimate, defensive, and general-purpose computing. Military applications are outside the project's intended scope.

## Repository layout

```text
KernOS/
├── README.md
├── .gitignore
├── CONTRIBUTING.md
├── SECURITY.md
├── BUILDROOT_REVISION.md
├── docs/
├── configs/
│   └── kernel/
├── sources/
│   └── kern_core/
└── br2-external/
    ├── configs/
    ├── board/
    └── package/
```

The exact source tree may evolve. The `buildroot/` checkout is treated as a build dependency rather than project-owned source; see [BUILDROOT_REVISION.md](BUILDROOT_REVISION.md).

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Boot process](docs/BOOT_PROCESS.md)
- [Build guide](docs/BUILD.md)
- [Filesystem and persistence](docs/FILESYSTEM.md)
- [Kernel configuration](docs/KERNEL.md)
- [Services](docs/SERVICES.md)
- [Security model](docs/SECURITY.md)
- [Testing and recovery](docs/TESTING.md)
- [Roadmap](docs/ROADMAP.md)
- [Changelog](docs/CHANGELOG.md)
- [Known gaps and verification status](docs/STATUS.md)

## Quick facts

| Item | Current value |
|---|---|
| Architecture | x86_64 |
| Kernel | Linux 6.6.164 |
| Build system | Buildroot 2026.11 development snapshot |
| Buildroot revision | `gcc30e37559` |
| C library | glibc |
| Init | BusyBox init |
| Base filesystem | SquashFS, read-only |
| Writable root overlay | OverlayFS with tmpfs upper/work |
| Application runtime | Python 3.15.2 |
| Main service | KERN Core / Flask |
| Primary test platform | VMware Workstation 26.0.1, UEFI |

These are recorded from the current development environment and should be updated when the build is deliberately upgraded.

## Build

Start with [docs/BUILD.md](docs/BUILD.md). Do not assume that a clean checkout is immediately buildable until the Buildroot revision, external-tree path, and local prerequisites have been verified.

## License

The project license has not yet been selected. Do not add a license grant or redistribute the project until the owner has made and recorded that decision.
