"""
Конечный автомат состояний платформы KERN.

Состояния: IDLE, ACTIVE, EMERGENCY, LOCKED.
Переход из LOCKED в IDLE требует ThreeKeysAuth.
Мьютекс защищает критические действия.
"""

import threading
from typing import Optional

from .three_keys import ThreeKeysAuth


class StateMachine:
    VALID_STATES = {"IDLE", "ACTIVE", "EMERGENCY", "LOCKED"}

    def __init__(self, initial_state: str = "IDLE"):
        if initial_state not in self.VALID_STATES:
            raise ValueError(
                f"Недопустимое начальное состояние: {initial_state}"
            )

        self._state = initial_state
        self._lock = threading.Lock()
        self._action_lock = threading.Lock()

    def transition(
        self,
        target_state: str,
        auth: Optional[ThreeKeysAuth] = None,
        *,
        provided_token: str = "",
        provided_hq_code: str = "",
        provided_hsm_id: str = ""
    ) -> bool:

        with self._lock:
            if not self._is_valid_transition(
                self._state,
                target_state,
                auth,
                provided_token,
                provided_hq_code,
                provided_hsm_id
            ):
                return False

            self._state = target_state
            return True

    def get_state(self) -> str:
        with self._lock:
            return self._state

    def attempt_rescue(self) -> bool:
        """
        Заготовка аварийного восстановления.
        Реальная процедура восстановления пока не реализована.
        """

        with self._action_lock:
            with self._lock:
                return self._state != "LOCKED"

    def start_mission(
        self,
        target: str,
        auth: Optional[ThreeKeysAuth] = None,
        *,
        provided_token: str = "",
        provided_hq_code: str = "",
        provided_hsm_id: str = ""
    ) -> bool:
        """Начать миссию и перевести автомат в ACTIVE."""

        if not isinstance(target, str) or not target.strip():
            return False

        with self._action_lock:
            with self._lock:
                if self._state != "IDLE":
                    return False

                if not self._is_valid_transition(
                    self._state,
                    "ACTIVE",
                    auth,
                    provided_token,
                    provided_hq_code,
                    provided_hsm_id
                ):
                    return False

                self._state = "ACTIVE"
                return True

    def _is_valid_transition(
        self,
        current: str,
        target: str,
        auth: Optional[ThreeKeysAuth],
        provided_token: str,
        provided_hq_code: str,
        provided_hsm_id: str
    ) -> bool:

        if target not in self.VALID_STATES:
            return False

        allowed_without_auth = {
            "IDLE": {"ACTIVE", "EMERGENCY"},
            "ACTIVE": {"IDLE", "EMERGENCY"},
            "EMERGENCY": {"IDLE"},
            "LOCKED": set()
        }

        # Выход из LOCKED допускается только после реальной
        # проверки всех трёх ключей.
        if current == "LOCKED" and target == "IDLE":
            if auth is None:
                return False

            return auth.verify(
                provided_token=provided_token,
                provided_hq_code=provided_hq_code,
                provided_hsm_id=provided_hsm_id,
                action_name="Переход из LOCKED в IDLE"
            )

        return target in allowed_without_auth.get(current, set())
