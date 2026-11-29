"""A small collection of beginner-friendly terminal tools."""

import random
import datetime


def calculator():
    """Run a basic four-operation calculator."""
    try:
        first_number = float(input("Enter the first number: "))
        operator = input("Choose an operation (+, -, *, /): ")
        second_number = float(input("Enter the second number: "))
    except ValueError:
        print("Please enter valid numbers.")
        return

    if operator == "+":
        result = first_number + second_number
    elif operator == "-":
        result = first_number - second_number
    elif operator == "*":
        result = first_number * second_number
    elif operator == "/":
        if second_number == 0:
            print("You cannot divide by zero.")
            return
        result = first_number / second_number
    else:
        print("Unknown operation. Choose +, -, *, or /.")
        return

    print("Result:", result)


def celsius_to_fahrenheit():
    """Convert a temperature from Celsius to Fahrenheit."""
    try:
        celsius = float(input("Enter temperature in Celsius: "))
    except ValueError:
        print("Please enter a valid number.")
        return

    fahrenheit = (celsius * 9 / 5) + 32
    print("Temperature in Fahrenheit:", fahrenheit)


def calculate_age():
    """Estimate age from a birth year using the current year."""
    try:
        birth_year = int(input("Enter your birth year: "))
    except ValueError:
        print("Please enter a whole-number year.")
        return

    current_year = datetime.datetime.now().year
    if birth_year < 1 or birth_year > current_year:
        print("Please enter a birth year between 1 and", current_year)
        return

    age = current_year - birth_year
    print("Your age is about", age, "years.")


def random_number():
    """Choose and display an integer within the user's range."""
    try:
        start = int(input("Enter the start of the range: "))
        end = int(input("Enter the end of the range: "))
    except ValueError:
        print("Please enter whole numbers for the range.")
        return

    if start > end:
        print("The start of the range cannot be greater than the end.")
        return

    print("Random number:", random.randint(start, end))


def show_menu():
    """Display the main menu."""
    print("\nPython Beginner Toolkit")
    print("1. Calculator")
    print("2. Celsius to Fahrenheit")
    print("3. Calculate age")
    print("4. Random number")
    print("5. Exit")


def main():
    """Show the menu repeatedly and run the selected tool."""
    while True:
        show_menu()
        choice = input("Choose an option (1-5): ")

        if choice == "1":
            calculator()
        elif choice == "2":
            celsius_to_fahrenheit()
        elif choice == "3":
            calculate_age()
        elif choice == "4":
            random_number()
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please choose a number from 1 to 5.")


if __name__ == "__main__":
    main()
