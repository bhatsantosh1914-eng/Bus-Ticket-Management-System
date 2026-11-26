
import json
from pathlib import Path

# Store the JSON file in the same folder as this Python file
DATA_FILE = Path(__file__).with_name("bookings.json")


class Booking:
    # Store one booking's information
    def __init__(self, booking_id, passenger_id, bus_id,
                 passenger_name, phone, seats, total_fare,
                 status="Confirmed"):

        self.booking_id = booking_id
        self.passenger_id = passenger_id
        self.bus_id = bus_id
        self.passenger_name = passenger_name
        self.phone = phone
        self.seats = int(seats)
        self.total_fare = float(total_fare)
        self.status = status

    # Convert booking object into a dictionary
    def to_dict(self):
        return self.__dict__.copy()

    # Create a booking object from a dictionary
    @classmethod
    def from_dict(cls, data):
        return cls(**data)


class BookingManager:
    # Connect with BusManager and load saved bookings
    def __init__(self, bus_manager):
        self.bus_manager = bus_manager
        self.bookings = []
        self.load_bookings()

    # Load bookings from the JSON file
    def load_bookings(self):
        if not DATA_FILE.exists():
            self.bookings = []
            self.save_bookings()
            return

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, list):
                raise ValueError()

            self.bookings = [Booking.from_dict(b) for b in data]

        except (json.JSONDecodeError, TypeError, ValueError, KeyError):
            raise ValueError("Invalid bookings.json file.")

    # Save all bookings into the JSON file
    def save_bookings(self):
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump([b.to_dict() for b in self.bookings],
                      file, indent=4)

    # Generate the next booking ID or passenger ID
    def next_id(self, attribute, prefix, start):
        numbers = []

        for b in self.bookings:
            value = getattr(b, attribute)
            number = value[len(prefix):]

            if value.startswith(prefix) and number.isdigit():
                numbers.append(int(number))

        return f"{prefix}{max(numbers, default=start - 1) + 1}"

    # Find a booking using its booking ID or passenger ID
    def find_booking(self, search_id):
        for b in self.bookings:
            if search_id.casefold() == b.booking_id.casefold() or \
               search_id.casefold() == b.passenger_id.casefold():
                return b
        return None

    # Book a new ticket
    def book_ticket(self):
        bus_id = input("Enter bus ID: ").strip()
        bus = self.bus_manager.get_bus(bus_id)

        if not bus:
            print("Bus not found.")
            return

        if bus.available_seats <= 0:
            print("Bus is fully booked.")
            return

        name = input("Passenger name: ").strip()
        if not name:
            print("Name is required.")
            return

        phone = input("Phone number: ").strip()
        if not phone.isdigit() or len(phone) != 10:
            print("Enter a valid 10-digit phone number.")
            return

        try:
            seats = int(input("Number of seats: "))
            if seats <= 0 or seats > bus.available_seats:
                print(f"Enter seats between 1 and {bus.available_seats}.")
                return
        except ValueError:
            print("Enter a valid number.")
            return

        # Generate IDs and calculate the total fare
        booking_id = self.next_id("booking_id", "B", 1001)
        passenger_id = self.next_id("passenger_id", "P", 1001)
        total_fare = bus.fare * seats

        # Create and store the new booking
        booking = Booking(booking_id, passenger_id, bus.bus_id,
                          name, phone, seats, total_fare)

        bus.available_seats -= seats
        self.bookings.append(booking)

        # Save both bus and booking information
        try:
            self.bus_manager.save_buses()
            self.save_bookings()
        except OSError:
            bus.available_seats += seats
            self.bookings.remove(booking)
            print("Booking could not be saved.")
            return

        print("\nTicket booked successfully!")
        print(f"Booking ID: {booking_id}")
        print(f"Passenger ID: {passenger_id}")
        print(f"Passenger: {name}")
        print(f"Bus: {bus.name} ({bus.bus_id})")
        print(f"Seats: {seats}")
        print(f"Total fare: {total_fare:.2f}")

    # Display the details of one booking
    def display_booking(self, b):
        bus = self.bus_manager.get_bus(b.bus_id)
        bus_name = bus.name if bus else "Bus unavailable"

        print("-" * 40)
        print(f"Booking ID: {b.booking_id}")
        print(f"Passenger ID: {b.passenger_id}")
        print(f"Name: {b.passenger_name}")
        print(f"Phone: {b.phone}")
        print(f"Bus: {bus_name} ({b.bus_id})")
        print(f"Seats: {b.seats}")
        print(f"Fare: {b.total_fare:.2f}")
        print(f"Status: {b.status}")

    # Search and display one booking
    def view_booking(self):
        search_id = input("Enter booking ID or passenger ID: ").strip()
        booking = self.find_booking(search_id)

        if booking:
            self.display_booking(booking)
        else:
            print("Booking not found.")

    # Display all bookings
    def view_all_bookings(self):
        if not self.bookings:
            print("No bookings found.")
            return

        for b in self.bookings:
            self.display_booking(b)

    # Cancel an existing booking
    def cancel_booking(self):
        search_id = input("Enter booking ID or passenger ID: ").strip()
        booking = self.find_booking(search_id)

        if not booking:
            print("Booking not found.")
            return

        if booking.status != "Confirmed":
            print("Booking already cancelled.")
            return

        bus = self.bus_manager.get_bus(booking.bus_id)
        if not bus:
            print("Bus not found.")
            return

        if bus.available_seats + booking.seats > bus.total_seats:
            print("Seat data is inconsistent.")
            return

        # Change status and return seats to the bus
        old_seats = bus.available_seats
        booking.status = "Cancelled"
        bus.available_seats += booking.seats

        # Save the updated information
        try:
            self.bus_manager.save_buses()
            self.save_bookings()
        except OSError:
            bus.available_seats = old_seats
            booking.status = "Confirmed"
            print("Cancellation could not be saved.")
            return

        print("Booking cancelled successfully!")
        print(f"Booking ID: {booking.booking_id}")
        print(f"Seats restored: {booking.seats}")

    # Generate the booking summary report
    def reports(self):
        confirmed = [b for b in self.bookings if b.status == "Confirmed"]
        cancelled = [b for b in self.bookings if b.status == "Cancelled"]

        revenue = sum(b.total_fare for b in confirmed)
        seats = sum(b.seats for b in confirmed)

        print("\n========== BUS SYSTEM REPORT ==========")
        print(f"Total buses: {len(self.bus_manager.buses)}")
        print(f"Total bookings: {len(self.bookings)}")
        print(f"Confirmed bookings: {len(confirmed)}")
        print(f"Cancelled bookings: {len(cancelled)}")
        print(f"Seats booked: {seats}")
        print(f"Total revenue: {revenue:.2f}")

        # Show available seats in each bus
        print("\nAvailable seats by bus:")
        for bus in self.bus_manager.buses:
            print(f"{bus.bus_id} - {bus.name}: "
                  f"{bus.available_seats}/{bus.total_seats}")
