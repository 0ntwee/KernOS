"""
Абстрактный интерфейс HSM (Hardware Security Module).
Контракт для реального ATECC608B и эмуляторов.
"""
from abc import ABC, abstractmethod

class HSMInterface(ABC):

    @abstractmethod
    def sign(self, data: bytes) -> bytes:
        """Генерация криптографической подписи данных."""
        pass

    @abstractmethod
    def verify(self, data: bytes, signature: bytes) -> bool:
        """Проверка подписи."""
        pass

    @abstractmethod
    def get_monotonic_counter(self) -> int:
        """Чтение монотонного счётчика (защита от отката)."""
        pass

    @abstractmethod
    def increment_counter(self) -> int:
        """Инкремент монотонного счётчика."""
        pass

    @abstractmethod
    def get_otp_code(self) -> str:
        """Получение одноразового кода из локального пула."""
        pass

    @abstractmethod
    def attest(self) -> str:
        """Аппаратная аттестация (ID + статус + счётчик)."""
        pass

    @abstractmethod
    def destroy_key_share(self) -> bool:
        """Уничтожение локальной доли S1 при вскрытии (Shamir §4)."""
        pass

    @abstractmethod
    def factory_reset(self) -> bool:
        """
        Восстановление после вскрытия (Свидетель §7).
        Сбрасывает ТОЛЬКО флаг уничтожения доли S1.
        Монотонный счётчик и tamper_count сохраняются —
        история вскрытий не стирается.
        """
        pass
