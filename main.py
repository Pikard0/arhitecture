from models import Client, HumanDriver, GasCar
from services import SmsNotifier, PushNotifier
from controller import TaxiController
from structural_patterns import (
    ExternalCryptoAPI, CryptoPaymentAdapter, NotificationAlert, UrgentNotificationAlert,
    IFleetComponent, SingleVehicle, FleetDivision, CarModelFactory, TaxiVehicleContext,
    BaseTrip, ChildSeatDecorator, WifiDecorator, RealOrderProcessor, SecurityProxyOrderProcessor
)


if __name__ == "__main__":
    print("--- Базова ініціалізація ---")
    car = GasCar("Skoda Octavia")
    driver = HumanDriver("Олег", car)
    notifier = PushNotifier()

    system = TaxiController(notifier, [driver])
    client = Client("Андрій", "+380990000000")


    print("\n=== Демонстрація шаблону Adapter ===")
    crypto_api = ExternalCryptoAPI()
    crypto_payment = CryptoPaymentAdapter("bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh", crypto_api)


    system.process_order(client, distance=15.0, payment_method=crypto_payment)

    print("\n=== Демонстрація шаблону Bridge ===")
    sms_sender = SmsNotifier()
    push_sender = PushNotifier()

    standard_alert = NotificationAlert(sms_sender)
    standard_alert.send(client.phone, "Ваше таксі прибуде за 5 хвилин.")

    urgent_alert = UrgentNotificationAlert(push_sender)
    urgent_alert.send(client.phone, "Зміна маршруту через затор!")

    print("\n=== Демонстрація шаблону Composite ===")
    car1 = SingleVehicle("Skoda Octavia", 5000.0)
    car2 = SingleVehicle("Renault Logan", 4000.0)
    car3 = SingleVehicle("Nissan Leaf", 3000.0)

    main_fleet = FleetDivision("Головний автопарк")
    eco_fleet = FleetDivision("Еко-відділення")
    standard_fleet = FleetDivision("Стандарт-відділення")

    standard_fleet.add(car1)
    standard_fleet.add(car2)
    eco_fleet.add(car3)

    main_fleet.add(standard_fleet)
    main_fleet.add(eco_fleet)

    print("\n[Вивід структури автопарку]")
    main_fleet.show_structure()

    print("\n[Розрахунок вартості для всього дерева]")
    total_cost = main_fleet.get_maintenance_cost()
    print(f"РАЗОМ вартість обслуговування автопарку: {total_cost} грн")

    print("\n=== Демонстрація шаблону Flyweight ===")
    skoda_flyweight = CarModelFactory.get_model("Skoda", "Octavia", "Comfort")
    skoda_cached = CarModelFactory.get_model("Skoda", "Octavia", "Comfort")
    print(f"Чи перекористовується об'єкт у пам'яті? {skoda_flyweight is skoda_cached}")

    taxi1 = TaxiVehicleContext("AA1234BB", "Центр міста", skoda_flyweight)
    taxi2 = TaxiVehicleContext("KA5678CC", "Залізничний вокзал", skoda_flyweight)
    taxi3 = TaxiVehicleContext("BC9999XX", "Аеропорт", CarModelFactory.get_model("Nissan", "Leaf", "Eco"))

    print("\n[Робота контекстів з пристосуванцем]")
    taxi1.display()
    taxi2.display()
    taxi3.display()

    print("\n=== Демонстрація шаблону Decorator ===")
    trip = BaseTrip(150.0)

    trip_with_seat = ChildSeatDecorator(trip)
    premium_trip = WifiDecorator(trip_with_seat)

    print("\n[Фінальний розрахунок]")
    print(f"Послуги: {premium_trip.get_description()}")
    print(f"Загальна вартість: {premium_trip.get_cost()} грн")

    print("\n=== Демонстрація шаблону Proxy ===")
    real_processor = RealOrderProcessor()
    proxy = SecurityProxyOrderProcessor(real_processor)

    print("\n[Спроба 1: Валідний клієнт]")
    proxy.process("Андрій", 12.5)

    print("\n[Спроба 2: Клієнт із чорного списку]")
    proxy.process("Іван_Спамер", 5.0)