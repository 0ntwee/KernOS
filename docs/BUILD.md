# Build guide

## Development environment

Recorded environment:

- Build host: Ubuntu 26.04.1 LTS (development VM).
- Project directory: `~/Desktop/kern-os`.
- Buildroot checkout: `~/Desktop/kern-os/buildroot`.
- External tree: `~/Desktop/kern-os/br2-external`.
- Build target: x86_64 VMware guest, UEFI.

These paths describe the current developer environment, not mandatory paths for all users.

## Required project inputs

- Buildroot at the pinned revision documented in `BUILDROOT_REVISION.md`.
- `br2-external/` project tree.
- Defconfig: `br2-external/configs/kern_vmware_defconfig`.
- Kernel fragment: `br2-external/board/kern/linux.config`.
- Project sources under `sources/`.

## Configure

From the Buildroot checkout:

```bash
cd ~/Desktop/kern-os/buildroot
make BR2_EXTERNAL=../br2-external kern_vmware_defconfig
```

Inspect the selected configuration before building:

```bash
grep -E '^(BR2_EXTERNAL|BR2_LINUX_KERNEL|BR2_PACKAGE_KERN_CORE)' .config
```

## Build

```bash
cd ~/Desktop/kern-os/buildroot
make
```

The current workflow produces images under:

`buildroot/output/images/`

The kernel image is expected at `output/images/bzImage`. The exact disk-image output depends on the project's post-image script and current configuration; verify the actual files rather than assuming a filename.

## Rebuild policy

For ordinary configuration changes, prefer a normal `make` after confirming the correct defconfig and fragment are active. Use package-specific clean/reconfigure targets only when there is a concrete reason. Record any clean targets used because they can trigger lengthy rebuilds.

## VMware test workflow

1. Keep a known-good VMDK unchanged as a rollback point.
2. Build the new disk image.
3. Convert the newly built disk image to a separate VMDK using the chosen conversion tool.
4. Attach the new VMDK to a test VM configured for UEFI.
5. Boot and inspect both the graphical console and serial log.
6. Verify login, KERN Core, and reboot behavior.
7. Promote the image to the known-good backup only after the test passes.

## Before publishing build instructions

The following still need exact verification from the current source tree:

- Full Buildroot commit hash.
- Exact image-generation and conversion commands.
- VMware virtual disk controller and disk layout.
- Whether the current GRUB source is copied into all generated EFI artifacts.
- A clean build from a fresh checkout.
