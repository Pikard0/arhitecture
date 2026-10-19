"""Породжувальні шаблони предметної області служби таксі."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from queue import Queue
from typing import Optional

from models import Car, ElectricCar, GasCar


class DispatchCenter:
    """Singleton: єдиний центр диспетчеризації замовлень.

    Attributes:
        active_orders: Кількість зареєстрованих активних замовлень.
    """
    _instance: Optional["DispatchCenter"] = None

    def __new__(cls) -> "DispatchCenter":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.active_orders = 0
        return cls._instance

    def register_order(self) -> int:
        """Реєструє замовлення та повертає його порядковий номер."""
        self.active_orders += 1
        return self.active_orders


@dataclass
class TripRequest:
    """Prototype запиту на поїздку.

    Attributes:
        pickup: Адреса посадки клієнта.
        destination: Адреса призначення.
        tariff: Назва тарифу.
        passengers: Кількість пасажирів.
    """
    pickup: str
    destination: str
    tariff: str = "Standard"
    passengers: int = 1

    def clone(self, **changes: object) -> "TripRequest":
        """Створює незалежну копію запиту із заданими змінами."""
        copy = deepcopy(self)
        for key, value in changes.items():
            setattr(copy, key, value)
        return copy


class CarFactory:
    """Базова фабрика для створення автомобілів через Factory Method."""
    def create_car(self, model: str) -> Car:
        """Створює автомобіль заданої моделі у конкретній фабриці."""
        raise NotImplementedError


class GasCarFactory(CarFactory):
    def create_car(self, model: str) -> Car:
        return GasCar(model)


class ElectricCarFactory(CarFactory):
    def create_car(self, model: str) -> Car:
        return ElectricCar(model)


class VehicleFamilyFactory:
    """Abstract Factory для узгодженої сім'ї авто та оплати."""
    def create_car(self) -> Car:
        raise NotImplementedError

    def create_payment(self):
        raise NotImplementedError


class EconomyFamilyFactory(VehicleFamilyFactory):
    def create_car(self) -> Car:
        return GasCar("Dacia Logan")

    def create_payment(self):
        from payments import CashPayment
        return CashPayment()


class EcoFamilyFactory(VehicleFamilyFactory):
    def create_car(self) -> Car:
        return ElectricCar("Nissan Leaf")

    def create_payment(self):
        from payments import CardPayment
        return CardPayment("4149-XXXX-XXXX-1234")


@dataclass
class Order:
    """Готове замовлення таксі, створене Builder-ом.

    Attributes:
        pickup: Адреса початку маршруту.
        destination: Адреса завершення маршруту.
        distance: Дистанція у кілометрах.
        tariff: Обраний тариф.
        payment_method: Об'єкт способу оплати.
    """
    pickup: str
    destination: str
    distance: float
    tariff: str
    payment_method: object


class OrderBuilder:
    """Builder для покрокового створення та перевірки замовлення таксі."""
    def __init__(self) -> None:
        self._pickup = ""
        self._destination = ""
        self._distance = 0.0
        self._tariff = "Standard"
        self._payment_method = None

    def from_address(self, value: str) -> "OrderBuilder":
        self._pickup = value
        return self

    def to_address(self, value: str) -> "OrderBuilder":
        self._destination = value
        return self

    def distance(self, value: float) -> "OrderBuilder":
        self._distance = value
        return self

    def tariff(self, value: str) -> "OrderBuilder":
        self._tariff = value
        return self

    def payment(self, value: object) -> "OrderBuilder":
        self._payment_method = value
        return self

    def build(self) -> Order:
        """Перевіряє обов'язкові дані та повертає готове замовлення."""
        if not self._pickup or not self._destination or self._distance <= 0:
            raise ValueError("Замовлення має містити адреси та додатну дистанцію")
        if self._payment_method is None:
            raise ValueError("Не вказано спосіб оплати")
        return Order(self._pickup, self._destination, self._distance,
                     self._tariff, self._payment_method)


class CarPool:
    """Object Pool для повторного використання обмеженого набору авто.

    Attributes:
        _available: Черга автомобілів, доступних для видачі.
    """
    def __init__(self, cars: list[Car]) -> None:
        self._available = Queue()
        for car in cars:
            self._available.put(car)

    def acquire(self) -> Car:
        """Видає вільний автомобіль або повідомляє, що пул порожній."""
        if self._available.empty():
            raise RuntimeError("Усі автомобілі зараз зайняті")
        return self._available.get()

    def release(self, car: Car) -> None:
        """Повертає автомобіль назад у пул доступних ресурсів."""
        self._available.put(car)
