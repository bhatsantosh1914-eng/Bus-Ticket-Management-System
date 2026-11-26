import json
from pathlib import Path


DATA_FILE = Path(__file__).with_name("buses.json")


class Bus:
    def __init__(
        self, bus_id, name, source, destination,
        fare, date, time, total_seats, available_seats=None
    ):
        self.bus_id = bus_id
        self.name = name
        self.source = source
        self.destination = destination
        self.fare = float(fare)
        self.date = date
        self.time = time
        self.total_seats = int(total_seats)
        self.available_seats = (
            int(total_seats) if available_seats is None
            else int(available_seats)
        )

    def to_dict(self):
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, data):
        return cls(**data)


class BusManager:
    def __init__(self):
        self.buses = []
        self.load_buses()

    def load_buses(self):
        if not DATA_FILE.exists():
            self.buses = []
            self.save_buses()
            return

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, list):
                raise ValueError("Bus data must be a list.")

            self.buses = [Bus.from_dict(item) for item in data]

        except (json.JSONDecodeError, TypeError, ValueError, KeyError):
            raise ValueError(
                "Invalid buses.json. Please check the data file."
            )

    def save_buses(self):
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(
                [bus.to_dict() for bus in self.buses],
                file,
                indent=4
            )

    def get_bus(self, bus_id):
        for bus in self.buses:
            if bus.bus_id.lower() == bus_id.lower():
                return bus
        return None

    def view_buses(self):
        if not self.buses:
            print("No buses available.")
            return

        print("\n" + "=" * 100)
        print(
            f"{'ID':<8}{'Name':<18}{'Source':<15}"
            f"{'Destination':<15}{'Fare':<10}"
            f"{'Date':<13}{'Time':<10}{'Seats':<10}"
        )
        print("-" * 100)

        for bus in self.buses:
            print(
                f"{bus.bus_id:<8}{bus.name:<18}"
                f"{bus.source:<15}{bus.destination:<15}"
                f"{bus.fare:<10.2f}{bus.date:<13}"
                f"{bus.time:<10}"
                f"{bus.available_seats}/{bus.total_seats:<10}"
            )

    def search_bus(self, source, destination):
        matches = [
            bus for bus in self.buses
            if bus.source.casefold() == source.casefold()
            and bus.destination.casefold() == destination.casefold()
        ]

        if not matches:
            print("No buses found for this route.")
            return

        for bus in matches:
            print(
                f"ID: {bus.bus_id} | Name: {bus.name} | "
                f"{bus.source} -> {bus.destination} | "
                f"Fare: {bus.fare:.2f} | Date: {bus.date} | "
                f"Time: {bus.time} | Seats: {bus.available_seats}"
            )

    def add_bus(self):
        bus_id = input("Enter bus ID: ").strip()

        if not bus_id or self.get_bus(bus_id):
            print("Invalid or duplicate bus ID.")
            return

        name = input("Enter bus name: ").strip()
        source = input("Enter source: ").strip()
        destination = input("Enter destination: ").strip()
        date = input("Enter travel date (YYYY-MM-DD): ").strip()
        time = input("Enter departure time (HH:MM): ").strip()

        if not all([name, source, destination, date, time]):
            print("All fields are required.")
            return

        try:
            from datetime import date as Date, time as Time

            Date.fromisoformat(date)
            Time.fromisoformat(time)

            fare = float(input("Enter fare per seat: "))
            seats = int(input("Enter total seats: "))

            if fare < 0 or seats <= 0:
                raise ValueError

        except ValueError:
            print("Invalid date, time, fare, or seat count.")
            return

        self.buses.append(
            Bus(
                bus_id, name, source, destination,
                fare, date, time, seats
            )
        )
        self.save_buses()
        print("Bus added successfully.")

    def update_bus(self):
        bus_id = input("Enter bus ID to update: ").strip()
        bus = self.get_bus(bus_id)

        if not bus:
            print("Bus not found.")
            return

        print("Leave a field empty to keep its current value.")

        fare = input(f"New fare ({bus.fare}): ").strip()
        source = input(f"New source ({bus.source}): ").strip()
        destination = input(
            f"New destination ({bus.destination}): "
        ).strip()
        date = input(f"New date ({bus.date}): ").strip()
        time = input(f"New time ({bus.time}): ").strip()

        try:
            from datetime import date as Date, time as Time

            if fare:
                new_fare = float(fare)
                if new_fare < 0:
                    raise ValueError("Fare cannot be negative.")
                bus.fare = new_fare

            if date:
                Date.fromisoformat(date)
                bus.date = date

            if time:
                Time.fromisoformat(time)
                bus.time = time

            if source:
                bus.source = source

            if destination:
                bus.destination = destination

        except ValueError as error:
            print(f"Invalid input: {error}")
            return

        self.save_buses()
        print("Bus updated successfully.")