#!/bin/sh
# Post-build скрипт для KernOS

set -e

echo "[POST-BUILD] Создание структуры overlayfs..."

# Создаём директории для overlayfs
mkdir -p ${TARGET_DIR}/var/overlay/var/log/{upper,work}
mkdir -p ${TARGET_DIR}/var/overlay/var/lib/{upper,work}
mkdir -p ${TARGET_DIR}/var/overlay/tmp/{upper,work}

# Создаём директории для логов и состояния KERN
mkdir -p ${TARGET_DIR}/var/log/kern
mkdir -p ${TARGET_DIR}/var/lib/kern
chmod 755 ${TARGET_DIR}/var/log/kern
chmod 755 ${TARGET_DIR}/var/lib/kern

# Копируем overlay-setup.sh
mkdir -p ${TARGET_DIR}/opt/kern/scripts
cp ${BR2_EXTERNAL_KERN_PATH}/../sources/overlay-setup.sh ${TARGET_DIR}/opt/kern/scripts/
chmod +x ${TARGET_DIR}/opt/kern/scripts/overlay-setup.sh

echo "[POST-BUILD] Структура overlayfs создана"
echo "[POST-BUILD] overlay-setup.sh скопирован в /opt/kern/scripts/"
