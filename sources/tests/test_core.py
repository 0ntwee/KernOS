"""Базовый тест пакета kern_core и HSM-эмулятора.
Каждый тест использует изолированный state_dir."""
import sys
import os
import shutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kern_core import Witness, StateMachine
from kern_core.hsm_mock import HSMMock


def _fresh_dir(name: str) -> str:
    """Создаёт чистую директорию для теста."""
    d = f"/tmp/kern_test_{name}"
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(d)
    return d


def test_hsm_mock():
    """Тест: HSM эмулятор, OTP и tamper-реакция."""
    d = _fresh_dir("hsm")
    hsm = HSMMock(state_dir=d)

    attest = hsm.attest()
    assert "KERN-VMWARE-MOCK-001" in attest
    assert hsm.get_monotonic_counter() == 0
    print("✓ HSM: Аттестация и счётчик OK")

    sig = hsm.sign(b"test data")
    assert len(sig) == 32
    assert hsm.get_monotonic_counter() == 1
    print("✓ HSM: Подпись и инкремент счётчика OK")

    otp1 = hsm.get_otp_code()
    otp2 = hsm.get_otp_code()
    assert otp1 != otp2
    assert len(otp1) == 8
    print(f"✓ HSM: OTP пул OK (OTP1: {otp1}, OTP2: {otp2})")

    hsm.destroy_key_share()
    try:
        hsm.get_otp_code()
        assert False, "Должно было выбросить исключение"
    except RuntimeError as e:
        assert "S1 DESTROYED" in str(e)
    print("✓ HSM: Tamper response (S1 destroyed) OK")


def test_hsm_recovery():
    """Тест: восстановление после вскрытия по «Свидетель §7»."""
    d = _fresh_dir("recovery")
    hsm = HSMMock(state_dir=d)

    hsm.sign(b"op1")          # счётчик -> 1
    hsm.destroy_key_share()   # S1 уничтожена, tamper_count -> 1
    assert hsm.get_monotonic_counter() == 1

    hsm.factory_reset()       # новая S1 провижинена
    assert "TAMPERED" not in hsm.attest()
    assert hsm.get_monotonic_counter() == 1, "Монотонный счётчик НЕ сбрасывается!"
    assert "T=1" in hsm.attest(), "История вскрытий сохраняется!"

    otp = hsm.get_otp_code()  # снова доступен
    assert len(otp) == 8
    print(f"✓ HSM: Восстановление OK. Счётчик сохранён: 1, OTP: {otp}")


def test_witness_with_hsm():
    """Тест: Свидетель с интеграцией HSM."""
    d = _fresh_dir("witness")
    w = Witness(filename="witness.txt", base_dir=d)
    w.clear()

    hsm = HSMMock(state_dir=d, witness=w)

    attest = hsm.attest()
    w.log("INFO", "HSM_MOCK", f"Инициализация. Аттестация: {attest}")

    otp = hsm.get_otp_code()
    w.log("AUTH", "THREE_KEYS", f"Запрос OTP. Код: {otp}")

    valid, issues = w.verify()
    assert valid, f"Цепочка должна быть валидной: {issues}"
    print("✓ Witness + HSM: Интеграция и логирование OK")


if __name__ == "__main__":
    test_hsm_mock()
    test_hsm_recovery()
    test_witness_with_hsm()
    print("\nВсе тесты HSM и Свидетеля пройдены.")
