"""
Модуль сутностей (Клієнт, Авто, Водій).
Демонструє принципи ISP та LSP.
"""
from abc import ABC, abstractmethod
from interfaces import IEngineRepairable, IBatteryChargeable


class Client:
    def __init__(self, name: str, phone: str):
        self.name = name
        self.phone = phone
        print(f"[Client.__init__] Створено клієнта: name='{name}'")


class Car(ABC):
    """Базовий клас автомобіля."""

    def __init__(self, model: str):
        self.model = model

    @abstractmethod
    def drive(self, distance: float) -> None:
        pass


class GasCar(Car, IEngineRepairable):
    """
    ISP: Цей клас реалізує ремонт двигуна, але не змушений
    реалізовувати непотрібний метод зарядки батареї.
    LSP: Повністю замінює базовий клас Car.
    """

    def drive(self, distance: float) -> None:
        print(f"[GasCar.drive] Авто {self.model} з ДВЗ проїхало {distance} км")

    def repair_engine(self) -> None:
        print(f"[GasCar.repair_engine] Двигун {self.model} відремонтовано")


class ElectricCar(Car, IBatteryChargeable):
    """
    ISP: Реалізує лише зарядку батареї. Не залежить від ремонту ДВЗ.
    """

    def drive(self, distance: float) -> None:
        print(f"[ElectricCar.drive] Електромобіль {self.model} проїхав {distance} км")

    def charge_battery(self) -> None:
        print(f"[ElectricCar.charge_battery] Батарею {self.model} заряджено")


class BaseDriver(ABC):
    """Базовий клас водія (LSP)."""

    def __init__(self, name: str, car: Car):
        self.name = name
        self.car = car
        self.is_available = True


class HumanDriver(BaseDriver):
    """Звичайний водій (LSP). Може повноцінно замінити BaseDriver."""

    def accept_order(self, trip_id: int):
        print(f"[HumanDriver.accept_order] Водій {self.name} прийняв замовлення #{trip_id}")
        self.is_available = False