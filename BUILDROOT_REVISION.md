# Buildroot dependency

The current development environment uses a Buildroot checkout at:

- Development snapshot: `2026.11-285-gcc30e37559`
- Recorded Git revision: `gcc30e37559`
- Local checkout path: `buildroot/`

The project-owned Buildroot external tree is `br2-external/`. The project defconfig is:

`br2-external/configs/kern_vmware_defconfig`

The external kernel fragment is:

`br2-external/board/kern/linux.config`

## Reproducibility note

The short revision above is recorded from the development environment. Before treating this as a reproducible pin, verify the full commit hash locally:

```bash
cd buildroot
git rev-parse HEAD
git status --short
```

Record the full hash here. A clean checkout can then be created from the official Buildroot repository and checked out at that exact commit.

Do not commit `buildroot/output/` or `buildroot/dl/`. Decide whether the Buildroot source should be provided through a Git submodule or a documented bootstrap command; the current `.gitignore` treats the local checkout as an external dependency.
