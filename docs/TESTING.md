# Testing and recovery

## Known-good milestone

A VMware guest has successfully booted through UEFI/GRUB, Linux, initramfs, SquashFS, OverlayFS, and `switch_root` into BusyBox init. KERN Core started and a local interactive login was reached.

A known-good VMDK was saved separately by the project owner. Keep that disk unchanged when testing new builds.

## Minimum smoke test

After each candidate build:

1. Cold boot the VM.
2. Confirm GRUB appears and starts the kernel.
3. Confirm the local VMware console becomes interactive.
4. Log in using the configured local account.
5. Run:

   ```sh
   uname -a
   mount
   ps
   ```

6. Confirm the expected root filesystem and overlay mounts.
7. Confirm KERN Core is running.
8. Check the service log, if configured.
9. Reboot and repeat the login/service checks.
10. Verify which application data survived reboot.

## Kernel and console checks

Where available, inspect:

```sh
dmesg | grep -Ei 'simpledrm|vmwgfx|fbcon|framebuffer'
cat /proc/cmdline
```

The exact available utilities depend on the BusyBox configuration.

## Regression policy

Do not overwrite the last known-good VMDK during testing. Keep candidate images separate and promote one only after the smoke test passes.

## Test record template

- Date:
- Source revision:
- Buildroot revision:
- Kernel version:
- VM firmware:
- VM CPU/RAM:
- Candidate image checksum:
- Cold boot:
- Interactive login:
- KERN Core:
- Reboot:
- Persistence:
- Serial log:
- Result:
- Known issues:
