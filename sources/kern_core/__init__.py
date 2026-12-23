"""
KERN Core — пакет основных сервисов платформы.

Публичный API:
    Witness          — протокол «Свидетель» (hash chain)
    ThreeKeysAuth    — протокол «Три Ключа»
    StateMachine     — конечный автомат состояний
    NightCycle       — сервис «Ночной Дозор»
    HSMInterface     — абстрактный интерфейс HSM
"""

from .witness import Witness
from .three_keys import ThreeKeysAuth
from .state_machine import StateMachine
from .night_cycle import NightCycle

__version__ = "0.1.0"
__all__ = [
    "Witness",
    "ThreeKeysAuth",
    "StateMachine",
    "NightCycle",
]
