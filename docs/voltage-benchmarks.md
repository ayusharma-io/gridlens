# Voltage measurement benchmarks

Run `pytest -q tests/test_voltage_benchmarks.py`. The default CI suite
discovers these cases. They use analytical signals and constructed intervals,
so no reference files or optional equipment are needed.

## One complete window

Sample a 100 V RMS fundamental at 12,000 samples/s for 2,400 samples,
starting at zero and excluding the final endpoint. This gives 10 cycles
at 50 Hz or 12 cycles at 60 Hz. Add in-phase sine terms of orders 3, 5,
7 and 9, each with the same RMS amplitude A. The test constructs the
samples directly without the GridLens generator.

Over whole cycles the sine terms are orthogonal. The exact RMS voltage is
`sqrt(100² + 4A²)`. Each harmonic contributes A percent of the 100 V
fundamental, so total distortion is `100 × sqrt(4A²) / 100 = 2A` percent.

| A (V) | THD (%) | Expected at 11 kV |
| ---: | ---: | --- |
| 0 | 0 | Pass |
| 2.5 | 5 | Pass at the limit |
| 2.50005 | 5.0001 | Fail on THD only |

The measurement assertions allow 1e-10 in the reported units (V, Hz or
percentage points). Removing one sample leaves no complete window. The
interval table must be empty and the standards check must reject it.

## Voltage classes and decision boundaries

The reference for the ordinary voltage classes is IEEE Std 519-2022,
Table 1, as reproduced in [Electrical Transients in Industrial Facilities,
Table 1](https://www.mdpi.com/1996-1073/17/17/4215).
These tests check the existing GridLens limits at the upper class edges
and 0.001 kV above them. They exclude special HVDC conditions.

| Bus voltage V (kV) | Individual harmonic (%) | THD (%) |
| --- | ---: | ---: |
| V ≤ 1 | 5 | 8 |
| 1 < V ≤ 69 | 3 | 5 |
| 69 < V ≤ 161 | 1.5 | 2.5 |
| V > 161 | 1 | 1.5 |

For 21 readings, the linear 95th percentile has zero-based index
`0.95 × 20 = 19`. One high outlier leaves the second-highest reading at
the decision boundary. A second reading 0.0001 percentage points above
the limit must fail, even though the displayed value rounds to the limit.
For 20 readings, index 18.05 gives 95% weight to the 19th reading and 5%
to the 20th. Combining 4.9 with 6.9 gives 5.0, while 6.902 gives 5.0001.

The comparison allows the same numerical tolerance used for EN 50160
harmonics, `1e-12 + 1e-12 × abs(limit)` percentage points. This absorbs
floating-point error, including the next representable value above the
limit. GridLens uses this tolerance solely for numerical comparisons.

These short records exercise the measurement code and percentile logic.
They do not reproduce a complete assessment period or establish certification.
