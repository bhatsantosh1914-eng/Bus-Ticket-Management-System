from bus import BusManager
from booking1 import BookingManager


def main():
    try:
        bus_manager = BusManager()
        booking_manager = BookingManager(bus_manager)
    except (OSError, ValueError) as error:
        print(f"Unable to start the system: {error}")
        return

    while True:
        print("\n" + "=" * 45)
        print("       BUS TICKET MANAGEMENT SYSTEM")
        print("=" * 45)
        print("1. View all available buses")
        print("2. Search bus by source and destination")
        print("3. Add a new bus")
        print("4. Update bus details")
        print("5. Book ticket")
        print("6. View a particular booking")
        print("7. View all bookings")
        print("8. Cancel booking")
        print("9. Reports")
        print("10. Exit")
        print("=" * 45)

        choice = input("Enter your choice (1-10): ").strip()

        try:
            if choice == "1":
                bus_manager.view_buses()

            elif choice == "2":
                source = input("Enter source: ").strip()
                destination = input("Enter destination: ").strip()

                bus_manager.search_bus(source, destination)

            elif choice == "3":
                bus_manager.add_bus()

            elif choice == "4":
                bus_manager.update_bus()

            elif choice == "5":
                booking_manager.book_ticket()

            elif choice == "6":
                booking_manager.view_booking()

            elif choice == "7":
                booking_manager.view_all_bookings()

            elif choice == "8":
                booking_manager.cancel_booking()

            elif choice == "9":
                booking_manager.reports()

            elif choice == "10":
                print("Thank you for using the Bus Ticket System!")
                break

            else:
                print("Invalid choice. Enter a number from 1 to 10.")

        except (OSError, ValueError) as error:
            print(f"Operation failed: {error}")


if __name__ == "__main__":
    main()