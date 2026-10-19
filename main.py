
from models import Client, HumanDriver, GasCar, ElectricCar
from payments import CashPayment, CardPayment
from services import PushNotifier
from controller import TaxiController
from creational_patterns import (
    CarPool, DispatchCenter, EcoFamilyFactory, EconomyFamilyFactory,
    ElectricCarFactory, GasCarFactory, OrderBuilder, TripRequest,
)

if __name__ == "__main__":
    print(" Ініціалізація служби таксі (SOLID + Creational Patterns) ")
    gas_car = GasCarFactory().create_car("Skoda Octavia")
    ev_car = ElectricCarFactory().create_car("Nissan Leaf")

    center_a = DispatchCenter()
    center_b = DispatchCenter()
    print(f"[Singleton] один диспетчерський центр: {center_a is center_b}")

    template = TripRequest("вул. Хрещатик, 1", "Аеропорт Бориспіль")
    print(f"[Prototype] клон: {template.clone(destination='Залізничний вокзал')}")

    family = EcoFamilyFactory()
    built_order = (OrderBuilder()
                   .from_address("вул. Шевченка, 10")
                   .to_address("площа Ринок")
                   .distance(15.5)
                   .tariff("Business")
                   .payment(family.create_payment())
                   .build())
    print(f"[Builder + Abstract Factory] {built_order.pickup} -> {built_order.destination}")

    pool = CarPool([family.create_car(), EconomyFamilyFactory().create_car()])
    pooled_car = pool.acquire()
    print(f"[Object Pool] отримано авто: {pooled_car.model}")
    pool.release(pooled_car)
    center_a.register_order()

    driver1 = HumanDriver("Олег", gas_car)
    driver2 = HumanDriver("Марія", ev_car)

    notifier = PushNotifier()
    system = TaxiController(notifier, [driver1, driver2])

    client1 = Client("Андрій", "+380990000000")

    print("\n Замовлення 1 (Оплата карткою) ")
    card_payment = CardPayment("4149-XXXX-XXXX-1234")
    system.process_order(client1, built_order.distance, built_order.payment_method)

    print("\n Ремонт авто (ISP) ")
    gas_car.repair_engine()
    ev_car.charge_battery()
