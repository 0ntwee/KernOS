"""
Протокол «Три Ключа».

Требует одновременного совпадения:
физического токена, кода из штаба и HSM-ID платформы.
"""

import hmac

from .witness import Witness


class ThreeKeysAuth:
    def __init__(
        self,
        witness: Witness,
        expected_token: str,
        expected_hq_code: str,
        expected_hsm_id: str
    ):
        self.witness = witness

        values = {
            "token": expected_token,
            "hq_code": expected_hq_code,
            "hsm_id": expected_hsm_id
        }

        for name, value in values.items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"Ожидаемый ключ {name} не должен быть пустым"
                )

        self.expected_token = expected_token.strip().upper()
        self.expected_hq_code = expected_hq_code.strip().upper()
        self.expected_hsm_id = expected_hsm_id.strip().upper()

    @staticmethod
    def _matches(provided: str, expected: str) -> bool:
        if not isinstance(provided, str):
            provided = ""

        normalized = provided.strip().upper()
        return hmac.compare_digest(normalized, expected)

    def verify(
        self,
        provided_token: str,
        provided_hq_code: str,
        provided_hsm_id: str,
        action_name: str = "КРИТИЧЕСКОЕ ДЕЙСТВИЕ"
    ) -> bool:

        token_match = self._matches(
            provided_token,
            self.expected_token
        )

        hq_match = self._matches(
            provided_hq_code,
            self.expected_hq_code
        )

        hsm_match = self._matches(
            provided_hsm_id,
            self.expected_hsm_id
        )

        if token_match and hq_match and hsm_match:
            self.witness.log(
                "AUTH",
                "THREE_KEYS",
                f"Авторизация успешна для: {action_name}"
            )

            self.witness.log(
                "ACTION",
                "PROTOCOL",
                f"ДОСТУП РАЗРЕШЁН: {action_name}"
            )

            return True

        failed_keys = []

        if not token_match:
            failed_keys.append("Токен")

        if not hq_match:
            failed_keys.append("Код штаба")

        if not hsm_match:
            failed_keys.append("HSM-ID")

        self.witness.log(
            "SECURITY",
            "THREE_KEYS",
            "ОШИБКА АВТОРИЗАЦИИ: "
            f"Несовпадение ключей ({', '.join(failed_keys)}) "
            f"при попытке: {action_name}"
        )

        self.witness.log(
            "BEACON",
            "PROTOCOL",
            "Блокировка сохранена. "
            "Увеличение интервала трансляции маяка."
        )

        return False
