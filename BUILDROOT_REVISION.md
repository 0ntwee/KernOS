# Buildroot dependency

The current development environment uses Buildroot:

- Development snapshot: `2026.11-285-gcc30e37559`
- Git commit: `cc30e375598767f9f26b14e0317bd6f95846e643`
- Local checkout path: `buildroot/`

The project-owned Buildroot external tree is `br2-external/`.
The project defconfig is:

`br2-external/configs/kern_vmware_defconfig`

The external kernel fragment is:

`br2-external/board/kern/linux.config`

## Reproducibility

The commit hash above was read from the local development checkout.
The bootstrap script `scripts/fetch-buildroot.sh` checks out this exact revision.

Do not commit `buildroot/output/` or `buildroot/dl/`.
The Buildroot checkout is a build dependency, not project-owned source.
