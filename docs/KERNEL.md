# Kernel configuration

## Baseline

- Architecture: x86_64.
- Kernel version: 6.6.164.
- Kernel image: `bzImage`.
- Kernel configuration fragment: `br2-external/board/kern/linux.config`.
- The fragment is referenced by `BR2_LINUX_KERNEL_CONFIG_FRAGMENT_FILES` in `br2-external/configs/kern_vmware_defconfig`.

## Important enabled capabilities

The project fragment explicitly enables:

```text
CONFIG_SQUASHFS=y
CONFIG_SQUASHFS_LZ4=y
CONFIG_OVERLAY_FS=y
CONFIG_PCI=y
CONFIG_X86_IO_APIC=y
CONFIG_ACPI=y
CONFIG_EFI=y
CONFIG_EFI_STUB=y
CONFIG_BLK_DEV_SD=y
CONFIG_ATA=y
CONFIG_SATA_AHCI=y
CONFIG_VMWARE_PVSCSI=y
CONFIG_SERIAL_8250=y
CONFIG_SERIAL_8250_CONSOLE=y
```

The display configuration added for the VMware local console is:

```text
CONFIG_FB=y
CONFIG_SYSFB_SIMPLEFB=y
CONFIG_DRM_SIMPLEDRM=y
CONFIG_DRM_FBDEV_EMULATION=y
CONFIG_FRAMEBUFFER_CONSOLE=y
CONFIG_DRM_VMWGFX=y
```

Kconfig resolves supporting symbols such as `FB_CORE`, `SYSFB`, `DRM_TTM_HELPER`, and `MAPPING_DIRTY_HELPERS`.

## Verification

After applying the kernel fragment and running the Buildroot kernel reconfiguration step, the following symbols were observed as `y`:

- `FB`
- `FB_CORE`
- `SYSFB`
- `SYSFB_SIMPLEFB`
- `DRM_SIMPLEDRM`
- `DRM_FBDEV_EMULATION`
- `FRAMEBUFFER_CONSOLE`
- `DRM_VMWGFX`

This confirms configuration selection, not by itself runtime driver binding. Runtime logs should be checked for SimpleDRM, vmwgfx, fbcon, and framebuffer initialization.

## Update discipline

When changing kernel settings:

1. Back up the current known-good configuration.
2. Prefer editing the project fragment over editing only `output/build/.../.config`.
3. Reconfigure through Buildroot.
4. Inspect the final `.config`.
5. Build and test before recording the change as complete.
