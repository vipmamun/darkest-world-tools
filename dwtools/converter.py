"""Unit converter: length, mass, temperature, data, time, speed."""

# factor = how many base units one of this unit equals
_LENGTH = {"mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0,
           "in": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344}
_MASS = {"mg": 0.001, "g": 1.0, "kg": 1000.0, "t": 1_000_000.0,
         "oz": 28.349523125, "lb": 453.59237}
_DATA = {"b": 1.0, "kb": 1024.0, "mb": 1024.0 ** 2, "gb": 1024.0 ** 3, "tb": 1024.0 ** 4}
_TIME = {"ms": 0.001, "s": 1.0, "min": 60.0, "h": 3600.0, "day": 86400.0, "week": 604800.0}
_SPEED = {"mps": 1.0, "kmh": 1000 / 3600, "mph": 1609.344 / 3600, "knot": 1852 / 3600}
_TEMP = {"c", "f", "k"}

_TABLES = [_LENGTH, _MASS, _DATA, _TIME, _SPEED]


def _to_celsius(value: float, unit: str) -> float:
    if unit == "c":
        return value
    if unit == "f":
        return (value - 32) * 5 / 9
    return value - 273.15  # kelvin


def _from_celsius(value: float, unit: str) -> float:
    if unit == "c":
        return value
    if unit == "f":
        return value * 9 / 5 + 32
    return value + 273.15


def convert(value: float, from_unit: str, to_unit: str) -> float:
    src, dst = from_unit.lower(), to_unit.lower()
    if src in _TEMP and dst in _TEMP:
        return _from_celsius(_to_celsius(value, src), dst)
    for table in _TABLES:
        if src in table and dst in table:
            return value * table[src] / table[dst]
    raise ValueError(
        f"cannot convert {from_unit} -> {to_unit}. "
        "Units: length mm/cm/m/km/in/ft/yd/mi, mass mg/g/kg/t/oz/lb, "
        "temp c/f/k, data b/kb/mb/gb/tb, time ms/s/min/h/day/week, speed mps/kmh/mph/knot"
    )
