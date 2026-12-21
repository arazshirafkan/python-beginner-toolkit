"""Central, deterministic unit definitions for offline conversions."""

from dataclasses import dataclass

from python_toolkit.core.errors import ValidationError


@dataclass(frozen=True, slots=True)
class UnitDefinition:
    """A unit expressed as value * factor + offset in its category base unit."""

    category: str
    name: str
    symbol: str
    factor: float
    offset: float = 0.0
    aliases: tuple[str, ...] = ()


UNIT_DEFINITIONS: tuple[UnitDefinition, ...] = (
    UnitDefinition("temperature", "Celsius", "C", 1.0, 273.15, ("celsius", "°c")),
    UnitDefinition(
        "temperature", "Fahrenheit", "F", 5 / 9, 255.3722222222222, ("fahrenheit", "°f")
    ),
    UnitDefinition("temperature", "Kelvin", "K", 1.0, 0.0, ("kelvin",)),
    UnitDefinition("length", "Millimetre", "mm", 0.001, aliases=("millimeter", "millimeters")),
    UnitDefinition("length", "Centimetre", "cm", 0.01, aliases=("centimeter", "centimeters")),
    UnitDefinition("length", "Metre", "m", 1.0, aliases=("meter", "meters")),
    UnitDefinition("length", "Kilometre", "km", 1000.0, aliases=("kilometer", "kilometers")),
    UnitDefinition("length", "Inch", "in", 0.0254, aliases=("inch", "inches")),
    UnitDefinition("length", "Foot", "ft", 0.3048, aliases=("foot", "feet")),
    UnitDefinition("length", "Yard", "yd", 0.9144, aliases=("yard", "yards")),
    UnitDefinition("length", "Mile", "mi", 1609.344, aliases=("mile", "miles")),
    UnitDefinition("mass", "Milligram", "mg", 0.000001, aliases=("milligram", "milligrams")),
    UnitDefinition("mass", "Gram", "g", 0.001, aliases=("gram", "grams")),
    UnitDefinition("mass", "Kilogram", "kg", 1.0, aliases=("kilogram", "kilograms")),
    UnitDefinition("mass", "Metric tonne", "tonne", 1000.0, aliases=("t", "metric_ton")),
    UnitDefinition("mass", "Ounce", "oz", 0.028349523125, aliases=("ounce", "ounces")),
    UnitDefinition("mass", "Pound", "lb", 0.45359237, aliases=("lbs", "pound", "pounds")),
    UnitDefinition("volume", "Millilitre", "ml", 0.000001, aliases=("milliliter", "milliliters")),
    UnitDefinition("volume", "Litre", "l", 0.001, aliases=("liter", "litre", "liters", "litres")),
    UnitDefinition("volume", "Cubic metre", "m3", 1.0, aliases=("cubic_meter", "cubic_metre")),
    UnitDefinition("volume", "US teaspoon", "tsp", 0.00000492892159375, aliases=("teaspoon",)),
    UnitDefinition("volume", "US tablespoon", "tbsp", 0.00001478676478125, aliases=("tablespoon",)),
    UnitDefinition("volume", "US cup", "cup", 0.0002365882365, aliases=("cups",)),
    UnitDefinition("volume", "US gallon", "gal", 0.003785411784, aliases=("gallon", "gallons")),
    UnitDefinition(
        "area", "Square millimetre", "mm2", 0.000001, aliases=("mm²", "square_millimetre")
    ),
    UnitDefinition(
        "area", "Square centimetre", "cm2", 0.0001, aliases=("cm²", "square_centimetre")
    ),
    UnitDefinition(
        "area", "Square metre", "m2", 1.0, aliases=("m²", "square_meter", "square_metre")
    ),
    UnitDefinition(
        "area", "Square kilometre", "km2", 1_000_000.0, aliases=("km²", "square_kilometre")
    ),
    UnitDefinition("area", "Hectare", "ha", 10_000.0, aliases=("hectares",)),
    UnitDefinition("area", "Acre", "acre", 4046.8564224, aliases=("acres",)),
    UnitDefinition("area", "Square foot", "ft2", 0.09290304, aliases=("ft²", "square_feet")),
    UnitDefinition("speed", "Metre per second", "m/s", 1.0, aliases=("mps",)),
    UnitDefinition("speed", "Kilometre per hour", "km/h", 1 / 3.6, aliases=("kph", "kmh")),
    UnitDefinition("speed", "Mile per hour", "mph", 0.44704, aliases=("mi/h",)),
    UnitDefinition("speed", "Knot", "kn", 0.5144444444444445, aliases=("knot", "knots")),
    UnitDefinition("speed", "Foot per second", "ft/s", 0.3048, aliases=("fps",)),
    UnitDefinition("time", "Millisecond", "ms", 0.001, aliases=("milliseconds",)),
    UnitDefinition("time", "Second", "s", 1.0, aliases=("sec", "second", "seconds")),
    UnitDefinition("time", "Minute", "min", 60.0, aliases=("minute", "minutes")),
    UnitDefinition("time", "Hour", "h", 3600.0, aliases=("hr", "hour", "hours")),
    UnitDefinition("time", "Day", "day", 86400.0, aliases=("d", "days")),
    UnitDefinition("time", "Week", "week", 604800.0, aliases=("weeks",)),
    UnitDefinition("pressure", "Pascal", "pa", 1.0, aliases=("pascal", "pascals")),
    UnitDefinition("pressure", "Kilopascal", "kpa", 1000.0, aliases=("kilopascal",)),
    UnitDefinition("pressure", "Bar", "bar", 100_000.0),
    UnitDefinition("pressure", "Standard atmosphere", "atm", 101325.0, aliases=("atmosphere",)),
    UnitDefinition("pressure", "Pound per square inch", "psi", 6894.757293168, aliases=("lb/in2",)),
    UnitDefinition("pressure", "Millimetre of mercury", "mmhg", 133.322387415, aliases=("torr",)),
    UnitDefinition("energy", "Joule", "j", 1.0, aliases=("joule", "joules")),
    UnitDefinition("energy", "Kilojoule", "kj", 1000.0, aliases=("kilojoule",)),
    UnitDefinition("energy", "Calorie", "cal", 4.184, aliases=("calorie", "calories")),
    UnitDefinition("energy", "Kilocalorie", "kcal", 4184.0, aliases=("food_calorie",)),
    UnitDefinition("energy", "Watt-hour", "wh", 3600.0, aliases=("watt_hour",)),
    UnitDefinition("energy", "Kilowatt-hour", "kwh", 3_600_000.0, aliases=("kilowatt_hour",)),
    UnitDefinition("energy", "British thermal unit", "btu", 1055.05585262),
    UnitDefinition("digital_storage", "Bit", "bit", 1.0, aliases=("bits", "b")),
    UnitDefinition("digital_storage", "Byte", "byte", 8.0, aliases=("bytes", "B")),
    UnitDefinition("digital_storage", "Kilobyte", "kb", 8_000.0, aliases=("kB",)),
    UnitDefinition("digital_storage", "Megabyte", "mb", 8_000_000.0, aliases=("MB",)),
    UnitDefinition("digital_storage", "Gigabyte", "gb", 8_000_000_000.0, aliases=("GB",)),
    UnitDefinition("digital_storage", "Terabyte", "tb", 8_000_000_000_000.0, aliases=("TB",)),
    UnitDefinition("digital_storage", "Kibibyte", "kib", 8192.0, aliases=("KiB",)),
    UnitDefinition("digital_storage", "Mebibyte", "mib", 8_388_608.0, aliases=("MiB",)),
    UnitDefinition("digital_storage", "Gibibyte", "gib", 8_589_934_592.0, aliases=("GiB",)),
    UnitDefinition("digital_storage", "Tebibyte", "tib", 8_796_093_022_208.0, aliases=("TiB",)),
)

CATEGORIES: tuple[str, ...] = tuple(dict.fromkeys(unit.category for unit in UNIT_DEFINITIONS))
