"""
Модуль абстрактних інтерфейсів.
ISP (Interface Segregation) DIP (Dependency Inversion).
"""
from abc import ABC, abstractmethod

class INotifier(ABC):
    """
    Абстракція сервісу сповіщень (DIP).
    Високорівневі модулі залежатимуть від цього інтерфейсу, а не від конкретних реалізацій.
    """
    @abstractmethod
    def notify(self, phone: str, message: str) -> None:
        pass

class IPaymentMethod(ABC):
    """
    Абстракція методу оплати (OCP та LSP).
    Дозволяє додавати нові методи оплати без зміни існуючого коду.
    """
    @abstractmethod
    def process_payment(self, amount: float) -> bool:
        pass

class IEngineRepairable(ABC):
    """ISP: ДВЗ."""
    @abstractmethod
    def repair_engine(self) -> None:
        pass

class IBatteryChargeable(ABC):
    """ISP: електромобілів."""
    @abstractmethod
    def charge_battery(self) -> None:
        pass