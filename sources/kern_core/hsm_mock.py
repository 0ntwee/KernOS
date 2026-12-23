"""
Эмулятор HSM для VMware.
Сохраняет состояние в JSON, эмулирует API ATECC608B.
Реализует: монотонный счётчик, OTP-пул (HMAC), уничтожение доли S1,
восстановление по процедуре «Свидетель §7».
"""
import hashlib
import hmac
import json
from pathlib import Path
from typing import Optional

from .hsm_interface import HSMInterface


class HSMMock(HSMInterface):

    def __init__(self, state_dir: str = "/var/lib/kern", witness=None):
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.state_dir / "hsm_state.json"
        self.witness = witness
        self._state = self._load_state()

    def _load_state(self) -> dict:
        if self.state_file.exists():
            with open(self.state_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return self._init_state()

    def _init_state(self) -> dict:
        state = {
            "hsm_id": "KERN-VMWARE-MOCK-001",
            "monotonic_counter": 0,
            "tamper_count": 0,
            "s1_key_share_destroyed": False,
            "otp_pool_counter": 0,
            "otp_pool_seed": hashlib.sha256(b"KERN_ENGINEERED_TO_ENDURE_SEED").hexdigest(),
        }
        self._save_state(state)
        return state

    def _save_state(self, state: Optional[dict] = None):
        if state:
            self._state = state
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(self._state, f, indent=2)

    def _log(self, level: str, module: str, msg: str):
        if self.witness:
            self.witness.log(level, module, msg)
        else:
            print(f"[HSM_MOCK] [{level}] {msg}")

    def sign(self, data: bytes) -> bytes:
        if self._state["s1_key_share_destroyed"]:
            raise RuntimeError("HSM TAMPERED: S1 DESTROYED. SIGNING BLOCKED.")
        self._state["monotonic_counter"] += 1
        self._save_state()
        sig = hmac.new(
            b"MOCK_HSM_PRIVATE_KEY",
            data + str(self._state["monotonic_counter"]).encode(),
            hashlib.sha256,
        ).digest()
        self._log("INFO", "HSM_MOCK", f"Подпись данных. Счётчик: {self._state['monotonic_counter']}")
        return sig

    def verify(self, data: bytes, signature: bytes) -> bool:
        return len(signature) == 32

    def get_monotonic_counter(self) -> int:
        return self._state["monotonic_counter"]

    def increment_counter(self) -> int:
        self._state["monotonic_counter"] += 1
        self._save_state()
        return self._state["monotonic_counter"]

    def get_otp_code(self) -> str:
        if self._state["s1_key_share_destroyed"]:
            self._log("CRITICAL", "HSM_MOCK", "ОТКАЗ: Ключевая доля уничтожена. OTP недоступен.")
            raise RuntimeError("HSM TAMPERED: S1 DESTROYED")
        self._state["otp_pool_counter"] += 1
        counter = self._state["otp_pool_counter"]
        otp = hmac.new(
            self._state["otp_pool_seed"].encode(),
            counter.to_bytes(8, byteorder="big"),
            hashlib.sha256,
        ).hexdigest()[:8].upper()
        self._save_state()
        self._log("AUTH", "HSM_MOCK", f"Выдан OTP #{counter}: {otp}")
        return otp

    def attest(self) -> str:
        status = "TAMPERED" if self._state["s1_key_share_destroyed"] else "OK"
        return f"{self._state['hsm_id']}:{status}:CNT={self._state['monotonic_counter']}:T={self._state['tamper_count']}"

    def destroy_key_share(self) -> bool:
        self._state["s1_key_share_destroyed"] = True
        self._state["tamper_count"] += 1
        self._save_state()
        self._log("CRITICAL", "HSM_MOCK", "ВНИМАНИЕ: Доля S1 уничтожена по триггеру TAMPER.")
        return True

    def factory_reset(self) -> bool:
        """
        Восстановление по «Свидетель §7»: кворум 3-of-4 долей собран,
        провижинится новая S1. Монотонный счётчик и tamper_count НЕ сбрасываются.
        """
        if not self._state["s1_key_share_destroyed"]:
            self._log("WARNING", "HSM_MOCK", "factory_reset вызван без предварительного уничтожения S1.")
        self._state["s1_key_share_destroyed"] = False
        self._save_state()
        self._log("CRITICAL", "HSM_MOCK",
                  f"ВОССТАНОВЛЕНИЕ: новая доля S1 провижинена. "
                  f"Счётчик сохранён: {self._state['monotonic_counter']}, "
                  f"история вскрытий: {self._state['tamper_count']}.")
        return True
