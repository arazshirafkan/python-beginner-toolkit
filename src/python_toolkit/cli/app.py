"""Command-line interface and interactive menu."""

import argparse
from collections.abc import Callable, Sequence

from python_toolkit.core.config import DEFAULT_CONFIG
from python_toolkit.core.errors import ToolkitError
from python_toolkit.core.registry import create_default_registry
from python_toolkit.modules.conversion.temperature import celsius_to_fahrenheit
from python_toolkit.modules.general_tools.age import estimate_age
from python_toolkit.modules.general_tools.random_number import random_integer
from python_toolkit.modules.math_tools.calculator import calculate


TOOL_REGISTRY = create_default_registry()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=DEFAULT_CONFIG.command_name,
        description=DEFAULT_CONFIG.description,
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {DEFAULT_CONFIG.version}",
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

    subparsers.add_parser("tools", help="List all registered tools.")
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
        "calc": _interactive_calculator,
        "temperature": _interactive_temperature,
        "age": _interactive_age,
        "random": _interactive_random,
    }
    tools = TOOL_REGISTRY.list_tools()
    while True:
        print(f"\n{DEFAULT_CONFIG.name}")
        for index, tool in enumerate(tools, start=1):
            print(f"{index}. {tool.name}")
        exit_option = len(tools) + 1
        print(f"{exit_option}. Exit")
        try:
            choice = input(f"Choose an option (1-{exit_option}): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            return 0

        if choice == str(exit_option):
            print("Goodbye!")
            return 0

        try:
            selected_index = int(choice) - 1
        except ValueError:
            print(f"Invalid choice. Please choose a number from 1 to {exit_option}.")
            continue
        if not 0 <= selected_index < len(tools):
            print(f"Invalid choice. Please choose a number from 1 to {exit_option}.")
            continue

        tool = tools[selected_index]
        try:
            actions[tool.key]()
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
        elif args.command == "tools":
            for tool in TOOL_REGISTRY.list_tools():
                print(f"{tool.key}: {tool.name} - {tool.description}")
    except ToolkitError as error:
        parser.exit(2, f"Error: {error}\n")
    return 0
