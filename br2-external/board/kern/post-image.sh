
#!/bin/sh
set -eu

GRUB_CFG="${BINARIES_DIR}/efi-part/EFI/BOOT/grub.cfg"
SOURCE_CFG="${BR2_EXTERNAL_KERN_PATH}/board/kern/grub/grub.cfg"

if [ ! -f "$SOURCE_CFG" ]; then
    echo "[KernOS] ERROR: Не найден $SOURCE_CFG"
    exit 1
fi

mkdir -p "$(dirname "$GRUB_CFG")"
cp "$SOURCE_CFG" "$GRUB_CFG"

echo "[KernOS] GRUB configuration installed:"
cat "$GRUB_CFG"
