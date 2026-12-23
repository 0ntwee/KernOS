#!/bin/sh
# OverlayFS setup для KernOS
# Монтирует writable-слои поверх read-only rootfs (squashfs)
# Соответствует: "Функциональный отказ" (read-only корень), "Свидетель" (журнал), HSM (состояние)

set -e

OVERLAY_BASE="/var/overlay"
MOUNT_POINTS=("/var/log" "/var/lib" "/tmp")

echo "[OVERLAY] Инициализация overlayfs..."

# Создаём базовую директорию для overlay
mkdir -p "$OVERLAY_BASE"

for mp in "${MOUNT_POINTS[@]}"; do
    upper="$OVERLAY_BASE${mp}/upper"
    work="$OVERLAY_BASE${mp}/work"

    # Создаём директории upper и work
    mkdir -p "$upper" "$work"

    # Монтируем overlayfs
    # lowerdir: текущее содержимое (read-only из squashfs)
    # upperdir: writable-слой (сохраняется между перезагрузками для /var/log и /var/lib)
    # workdir: техническая директория overlayfs
    mount -t overlay overlay \
        -o "lowerdir=$mp,upperdir=$upper,workdir=$work" \
        "$mp"

    echo "[OVERLAY] Смонтирован: $mp"
done

# Для /tmp используем tmpfs (не сохраняется между перезагрузками)
# Это уже сделано выше через overlay, но можно явно указать tmpfs для производительности
# mount -t tmpfs tmpfs /tmp

echo "[OVERLAY] Готово. Writable-слои активны."
