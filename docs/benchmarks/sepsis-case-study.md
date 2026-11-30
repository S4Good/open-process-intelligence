# Real-World Benchmark: Sepsis Cases Event Log

## Overview

Open Process Intelligence (OPI) v0.1.0 was evaluated against
a publicly available real-world hospital event log on
30 November 2026.

The objective was to verify analytical correctness using
external data rather than synthetic demonstration data.

## Dataset

- Name: Sepsis Cases - Event Log
- Author: Felix Mannhardt
- Publisher: 4TU Research Data
- Publication year: 2016
- DOI: 10.4121/uuid:915d2bfb-7e84-49ad-a286-dc35f063a460
- Format: XES
- Cases: 1,050
- Events: 15,214
- Activities: 16

Original dataset:
https://doi.org/10.4121/uuid:915d2bfb-7e84-49ad-a286-dc35f063a460

## Methodology

The published OPI v0.1.0 package was installed from
official PyPI in an independent Python 3.12 environment.

The original XES dataset was converted into a CSV event
log containing case identifiers, activity names and timestamps.

Reference calculations were independently implemented using
Python's standard library without OPI, Pandas or PM4Py.

All transition frequencies, process variant frequencies,
start and end activities, duration statistics and transition
performance statistics were compared.

Floating-point comparisons used a relative tolerance of
1e-9 and an absolute tolerance of 1e-6.

Percentiles used linear interpolation.

## Benchmark Results

| Metric | Result |
|---|---:|
| Cases | 1,050 |
| Events | 15,214 |
| Activities | 16 |
| Process variants | 846 |
| Distinct transitions | 115 |
| Total transitions | 14,164 |
| Average duration | 28.47 days |
| Median duration | 5.34 days |
| Maximum duration | 422.32 days |
| P90 duration | 92.73 days |
| P95 duration | 163.81 days |
| Benchmark checks passed | 21/21 |

All 21 independent comparison checks passed.

No modifications to the published OPI analytical engine
were required.

## Process Visualization

![Sepsis Process Map](sepsis-process-map.png)

The visualization was generated from OPI transition
frequencies using Graphviz.

Only transitions occurring at least 50 times are displayed
to improve readability.

## Engineering Findings

### CSV identifier preservation

The identifier NA was incorrectly interpreted as a missing
value by the default Pandas CSV importer, affecting 24 events.

OPI correctly rejected the invalid input.

The issue was resolved by preserving identifiers as strings
and disabling default missing-value token interpretation.

No records were removed.

### Simultaneous events

The dataset contains 4,447 adjacent event pairs with identical
timestamps.

Stable source ordering was used for these events. Their true
chronological order cannot be established from timestamps alone.

Future versions should support explicit event ordering and
data quality warnings.

### Bottleneck interpretation

Transition durations represent elapsed time between recorded
activities. Long intervals do not necessarily indicate
operational inefficiency or poor clinical care.

Business and clinical context are required.

## Limitations

- Validation covers one real-world benchmark dataset.
- Dataset mirror authenticity was not independently verified
  against the original archive checksum.
- The benchmark validates numerical agreement under the
  selected event-ordering and percentile conventions.
- Clinical interpretation and production readiness were
  not evaluated.
- OPI v0.1.0 remains alpha software.

## Conclusion

OPI v0.1.0 demonstrated successful real-world process
discovery, variant analysis, performance analysis and
transition-level analytics.

All independently compared analytical metrics agreed within
the defined numerical tolerance.

## Software

- GitHub: https://github.com/S4Good/open-process-intelligence
- PyPI: https://pypi.org/project/open-process-intelligence/0.1.0/
- License: AGPL-3.0-or-later
