#!/bin/bash
# Тест overlayfs с настоящим squashfs (как в реальной KernOS)
# Эмулирует: squashfs (read-only rootfs) + overlay (writable слой)

set -e

TEST_DIR="/tmp/kern_overlay_test"
echo "[TEST] Очистка тестовой директории..."
rm -rf "$TEST_DIR"
mkdir -p "$TEST_DIR"/{rootfs_src,var/log,var/lib,tmp,overlay,mount}

# Создаём исходные файлы для squashfs
echo "[TEST] Создание содержимого rootfs..."
mkdir -p "$TEST_DIR/rootfs_src/var/log"
mkdir -p "$TEST_DIR/rootfs_src/var/lib"
mkdir -p "$TEST_DIR/rootfs_src/tmp"

echo "genesis_hash=GENESIS" > "$TEST_DIR/rootfs_src/var/log/witness_log.txt"
echo '{"monotonic_counter": 0}' > "$TEST_DIR/rootfs_src/var/lib/hsm_state.json"

# Создаём squashfs образ (настоящий read-only)
echo "[TEST] Создание squashfs образа..."
mksquashfs "$TEST_DIR/rootfs_src" "$TEST_DIR/rootfs.sqsh" \
    -noappend -no-exports -quiet

# Монтируем squashfs как read-only (как будет в реальной KernOS)
echo "[TEST] Монтирование squashfs (read-only)..."
sudo mount -t squashfs "$TEST_DIR/rootfs.sqsh" "$TEST_DIR/mount" -o loop,ro

echo "[TEST] Read-only rootfs смонтирован. Попытка прямой записи..."
if echo "test" >> "$TEST_DIR/mount/var/log/witness_log.txt" 2>/dev/null; then
    echo "[FAIL] Прямая запись в squashfs возможна (тест некорректен)"
    sudo umount "$TEST_DIR/mount"
    exit 1
else
    echo "[OK] Прямая запись заблокирована (squashfs read-only)"
fi

# Настраиваем overlayfs поверх squashfs
echo "[TEST] Настройка overlayfs..."
OVERLAY_BASE="$TEST_DIR/overlay"
mkdir -p "$OVERLAY_BASE/var/log/upper" "$OVERLAY_BASE/var/log/work"
mkdir -p "$OVERLAY_BASE/var/lib/upper" "$OVERLAY_BASE/var/lib/work"
mkdir -p "$OVERLAY_BASE/tmp/upper" "$OVERLAY_BASE/tmp/work"

# Монтируем overlay для /var/log
sudo mount -t overlay overlay \
    -o "lowerdir=$TEST_DIR/mount/var/log,upperdir=$OVERLAY_BASE/var/log/upper,workdir=$OVERLAY_BASE/var/log/work" \
    "$TEST_DIR/var/log"

# Монтируем overlay для /var/lib
sudo mount -t overlay overlay \
    -o "lowerdir=$TEST_DIR/mount/var/lib,upperdir=$OVERLAY_BASE/var/lib/upper,workdir=$OVERLAY_BASE/var/lib/work" \
    "$TEST_DIR/var/lib"

echo "[TEST] Overlay смонтирован. Проверка записи..."

# Тест 1: Запись в /var/log (журнал "Свидетеля")
echo "[2026-12-08 12:00:00] [INFO] [TEST] Тестовая запись" >> "$TEST_DIR/var/log/witness_log.txt"
if grep -q "Тестовая запись" "$TEST_DIR/var/log/witness_log.txt"; then
    echo "[OK] Запись в /var/log через overlay работает"
else
    echo "[FAIL] Запись в /var/log не работает"
    sudo umount "$TEST_DIR/var/log" "$TEST_DIR/var/lib" "$TEST_DIR/mount"
    exit 1
fi

# Тест 2: Запись в /var/lib (состояние HSM)
echo '{"monotonic_counter": 1}' > "$TEST_DIR/var/lib/hsm_state.json"
if grep -q "monotonic_counter" "$TEST_DIR/var/lib/hsm_state.json"; then
    echo "[OK] Запись в /var/lib через overlay работает"
else
    echo "[FAIL] Запись в /var/lib не работает"
    sudo umount "$TEST_DIR/var/log" "$TEST_DIR/var/lib" "$TEST_DIR/mount"
    exit 1
fi

# Тест 3: Чтение исходных файлов из lowerdir (squashfs)
if grep -q "genesis_hash=GENESIS" "$TEST_DIR/var/log/witness_log.txt"; then
    echo "[OK] Чтение из lowerdir (squashfs) работает"
else
    echo "[FAIL] Чтение из lowerdir не работает"
    sudo umount "$TEST_DIR/var/log" "$TEST_DIR/var/lib" "$TEST_DIR/mount"
    exit 1
fi

# Тест 4: Данные в upperdir (writable-слой), а не в squashfs
if grep -q "Тестовая запись" "$OVERLAY_BASE/var/log/upper/witness_log.txt"; then
    echo "[OK] Данные записаны в upperdir (writable-слой)"
else
    echo "[FAIL] Данные не в upperdir"
    sudo umount "$TEST_DIR/var/log" "$TEST_DIR/var/lib" "$TEST_DIR/mount"
    exit 1
fi

# Тест 5: Squashfs остался неизменным (физически read-only)
if grep -q "Тестовая запись" "$TEST_DIR/mount/var/log/witness_log.txt" 2>/dev/null; then
    echo "[FAIL] Squashfs был модифицирован (нарушение read-only)"
    sudo umount "$TEST_DIR/var/log" "$TEST_DIR/var/lib" "$TEST_DIR/mount"
    exit 1
else
    echo "[OK] Squashfs остался read-only (неизменным)"
fi

echo ""
echo "[TEST] Все 5 тестов overlayfs пройдены."
echo "[TEST] Структура:"
echo "  - Read-only squashfs: $TEST_DIR/mount (loop)"
echo "  - Writable upper: $OVERLAY_BASE"
echo "  - Merged view: $TEST_DIR/var"
echo ""
echo "[TEST] Для очистки выполни:"
echo "  sudo umount $TEST_DIR/var/log"
echo "  sudo umount $TEST_DIR/var/lib"
echo "  sudo umount $TEST_DIR/mount"
echo "  rm -rf $TEST_DIR"
