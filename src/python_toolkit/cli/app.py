"""Command-line interface and interactive menu."""

import argparse
from collections.abc import Callable, Sequence

from python_toolkit.core.errors import ToolkitError
from python_toolkit.modules.conversion.temperature import celsius_to_fahrenheit
from python_toolkit.modules.general_tools.age import estimate_age
from python_toolkit.modules.general_tools.random_number import random_integer
from python_toolkit.modules.math_tools.calculator import calculate


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python-toolkit",
        description="Beginner-friendly Python tools.",
    )
    subparsers = parser.add_subparsers(dest="command")

    calc = subparsers.add_parser("calc", help="Calculate an arithmetic operation.")
    calc.add_argument("first", type=float)
    calc.add_argument("operator", choices=("+", "-", "*", "/"))
    calc.add_argument("second", type=float)

    temperature = subparsers.add_parser(
        "temperature", help="Convert Celsius to Fahrenheit."
    )
    temperature.add_argument("celsius", type=float)

    age = subparsers.add_parser("age", help="Estimate age from a birth year.")
    age.add_argument("birth_year", type=int)

    random_parser = subparsers.add_parser("random", help="Generate a random integer.")
    random_parser.add_argument("start", type=int)
    random_parser.add_argument("end", type=int)
    return parser


def _interactive_calculator() -> None:
    first = float(input("Enter the first number: "))
    operator = input("Choose an operation (+, -, *, /): ").strip()
    second = float(input("Enter the second number: "))
    print("Result:", calculate(first, operator, second))


def _interactive_temperature() -> None:
    celsius = float(input("Enter temperature in Celsius: "))
    print("Temperature in Fahrenheit:", celsius_to_fahrenheit(celsius))


def _interactive_age() -> None:
    birth_year = int(input("Enter your birth year: "))
    print("Your age is about", estimate_age(birth_year), "years.")


def _interactive_random() -> None:
    start = int(input("Enter the start of the range: "))
    end = int(input("Enter the end of the range: "))
    print("Random number:", random_integer(start, end))


def _run_interactive() -> int:
    actions: dict[str, Callable[[], None]] = {
        "1": _interactive_calculator,
        "2": _interactive_temperature,
        "3": _interactive_age,
        "4": _interactive_random,
    }
    while True:
        print("\nPython Beginner Toolkit")
        print(
            "1. Calculator\n2. Celsius to Fahrenheit\n3. Calculate age"
            "\n4. Random number\n5. Exit"
        )
        try:
            choice = input("Choose an option (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            return 0

        if choice == "5":
            print("Goodbye!")
            return 0

        action = actions.get(choice)
        if action is None:
            print("Invalid choice. Please choose a number from 1 to 5.")
            continue

        try:
            action()
        except ToolkitError as error:
            print(f"Error: {error}")
        except (ValueError, OverflowError):
            print("Please enter a valid value.")


def main(argv: Sequence[str] | None = None) -> int:
    """Run the interactive menu or a direct command."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        return _run_interactive()

    try:
        if args.command == "calc":
            print(calculate(args.first, args.operator, args.second))
        elif args.command == "temperature":
            print(celsius_to_fahrenheit(args.celsius))
        elif args.command == "age":
            print(estimate_age(args.birth_year))
        elif args.command == "random":
            print(random_integer(args.start, args.end))
    except ToolkitError as error:
        parser.exit(2, f"Error: {error}\n")
    return 0
