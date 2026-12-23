# KernOS

**KernOS** is an experimental x86_64 Linux-based operating-system project built with Buildroot. Its current design combines a read-only SquashFS system image, an early OverlayFS root, BusyBox init, and Python-based KERN Core services.

> **Release:** `v0.1.0-alpha` — source-only alpha checkpoint.
> **Status:** experimental prototype, not production-ready.

## Current state

The project has demonstrated an interactive VMware boot using an earlier development image. The source tree is now version-controlled, including the Buildroot external tree and KERN Core sources.

Important: the KERN Core source changes in commit `16d548a` have not yet been rebuilt into a new image or verified in the guest. The successful boot record below refers to the earlier development baseline, not to a newly validated release image.

## Demonstrated development baseline

- UEFI boot through GRUB.
- Linux kernel 6.6.164 booting in VMware.
- Initramfs execution and discovery of the SquashFS system partition.
- OverlayFS root creation and `switch_root`.
- BusyBox init and the SysV-style `/etc/init.d/rcS` sequence.
- KERN Core Python application starting with Flask.
- Interactive local console in the VMware guest.

The persistent Buildroot kernel fragment is `br2-external/board/kern/linux.config`.

## Source-level changes in this alpha

- Added the project Buildroot external tree and KERN Core sources to the repository.
- Pinned the Buildroot dependency to a full commit.
- Updated the KERN Core orchestrator with loopback binding, a defined SQLite path, map-service error handling, and route-cost optimization.
- Updated StateMachine mission transitions and ThreeKeys key comparison.

These latest source changes are recorded in Git but have not yet been runtime-validated in a newly built image.

## Known limitations

- The map service expected by the orchestrator is not included in this repository. Mission planning and map visualization therefore require a separately implemented service.
- OverlayFS upper/work use tmpfs; runtime writes are lost after reboot.
- The SQLite mission database is not guaranteed to persist across reboot.
- Flask's built-in development server is not production-ready.
- StateMachine, ThreeKeys, Witness, and HSM mock components are prototypes, not a completed security architecture.
- The HSM mock is software emulation, not hardware-backed security.
- A clean build from a fresh clone has not been demonstrated.
- The latest KERN Core changes have not been included in a newly boot-tested image.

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
├── scripts/
├── sources/
│   ├── kern_core/
│   ├── protector/
│   └── tests/
└── br2-external/
    ├── configs/
    ├── board/
    ├── package/
    └── rootfs-overlay/
````

The `buildroot/` checkout is treated as a build dependency rather than project-owned source; see BUILDROOT_REVISION.md.

## **Documentation**

- [Architecture](https://docs/ARCHITECTURE.md?utm_source=chatgpt.com)
    
- [Boot process](https://docs/BOOT_PROCESS.md?utm_source=chatgpt.com)
    
- [Build guide](https://docs/BUILD.md?utm_source=chatgpt.com)
    
- [Filesystem and persistence](https://docs/FILESYSTEM.md?utm_source=chatgpt.com)
    
- [Kernel configuration](https://docs/KERNEL.md?utm_source=chatgpt.com)
    
- [Services](https://docs/SERVICES.md?utm_source=chatgpt.com)
    
- [Security model](https://docs/SECURITY.md?utm_source=chatgpt.com)
    
- [Testing and recovery](https://docs/TESTING.md?utm_source=chatgpt.com)
    
- [Roadmap](https://docs/ROADMAP.md?utm_source=chatgpt.com)
    
- [Changelog](https://docs/CHANGELOG.md?utm_source=chatgpt.com)
    
- [Known gaps and verification status](https://docs/STATUS.md?utm_source=chatgpt.com)
    
- [v0.1.0-alpha release notes](https://docs/RELEASE_NOTES_v0.1.0-alpha.md?utm_source=chatgpt.com)
    

## **Quick facts**

| Item                         | Current value                              |
| ---------------------------- | ------------------------------------------ |
| Architecture                 | x86_64                                     |
| Kernel                       | Linux 6.6.164                              |
| Build system                 | Buildroot 2026.11 development snapshot     |
| Buildroot revision           | `cc30e375598767f9f26b14e0317bd6f95846e643` |
| C library                    | glibc                                      |
| Init                         | BusyBox init                               |
| Base filesystem              | SquashFS, read-only                        |
| Writable root overlay        | OverlayFS with tmpfs upper/work            |
| Application runtime          | Python 3.15.2                              |
| Main service                 | KERN Core / Flask                          |
| Primary development platform | VMware Workstation, UEFI                   |

These values describe the recorded development environment and should be updated when the build is deliberately upgraded.

## **Build**

Start with [docs/BUILD.md](https://docs/BUILD.md?utm_source=chatgpt.com). A clean checkout is not yet guaranteed to build without additional work.

## **License**

The project-wide license has not yet been selected. The KERN Core Buildroot package currently declares `AGPL-3.0` in its package metadata; this does not by itself settle the licensing of the whole repository.

Do not add a repository-wide license grant or redistribute the project until the owner has made and recorded that decision.  
