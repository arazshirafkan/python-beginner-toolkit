# Conversion Toolkit

The Conversion Toolkit performs deterministic, offline unit conversions. It uses a central catalogue of unit definitions and a shared base-unit model:

`base_value = value * factor + offset`

`converted_value = (base_value - target_offset) / target_factor`

Offsets are used for temperature scales; all other current units use a zero offset. Conversions are permitted only within the same category.

## Supported categories and units

| Category | Supported units |
|---|---|
| Temperature | Celsius (C), Fahrenheit (F), Kelvin (K) |
| Length | mm, cm, m, km, in, ft, yd, mi |
| Mass | mg, g, kg, metric tonne, oz, lb |
| Volume | ml, l, m3, US tsp, tbsp, cup, US gal |
| Area | mm2, cm2, m2, km2, ha, acre, ft2 |
| Speed | m/s, km/h, mph, knot, ft/s |
| Time | ms, s, min, h, day, week |
| Pressure | Pa, kPa, bar, atm, psi, mmHg |
| Energy | J, kJ, cal, kcal, Wh, kWh, BTU |
| Digital storage | bit, byte, decimal KB/MB/GB/TB, binary KiB/MiB/GiB/TiB |

Digital storage uses the SI decimal convention for KB, MB, GB, and TB (powers of 1000 bytes), and the IEC binary convention for KiB, MiB, GiB, and TiB (powers of 1024 bytes). The bit and byte symbols are case-sensitive: `b` means bit and `B` means byte.

Volume units tsp, tbsp, cup, and gal are US customary units. Mass tonne means metric tonne. These conventions are intentional to avoid ambiguous regional definitions.

## CLI usage

Convert a value:

```bash
python -m python_toolkit convert 1 km mi
python -m python_toolkit convert 32 F C
python -m python_toolkit convert 1 MB MiB
python -m python_toolkit convert 36 km/h m/s
```

List every supported unit or filter by category:

```bash
python -m python_toolkit units
python -m python_toolkit units length
python -m python_toolkit units digital_storage
```

The existing command remains available:

```bash
python -m python_toolkit temperature 25
```

## Validation and precision

- Values must be real, finite numbers; booleans, NaN, and infinities are rejected.
- Unknown units and incompatible categories raise the toolkit's `ValidationError`.
- Numeric overflow is reported as a validation error rather than leaking an infinity.
- Results use Python floating-point arithmetic. Small representation differences are expected; callers should use a tolerance when comparing non-integer results.
- Unit definitions and conversions require no network connection or runtime dependency.

## Currency

Currency conversion is intentionally not part of the deterministic offline catalogue. Exchange rates are time-sensitive and require a trustworthy data source, retrieval timestamp, and stale-rate handling. A future optional online adapter may add this without making ordinary unit conversions depend on a network or API key.
