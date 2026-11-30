# Reproducible Real-World Benchmark

## Requirements

- Python 3.12
- Open Process Intelligence v0.1.0

## Installation

    python -m pip install open-process-intelligence==0.1.0

## Dataset

Sepsis Cases Event Log

Original dataset:
https://doi.org/10.4121/uuid:915d2bfb-7e84-49ad-a286-dc35f063a460

Public mirror:
https://huggingface.co/datasets/kondratevakate/sepsis-cases-event-log/resolve/main/sepsis.xes.gz

Download the file into data/benchmarks/sepsis.xes.gz.

The raw dataset is not distributed with this repository.
The mirror checksum has not been independently verified.

## Prepare the dataset

    python benchmarks/prepare_sepsis.py

## Run the benchmark

    python benchmarks/sepsis_benchmark.py

## Expected results

- Cases: 1,050
- Events: 15,214
- Activities: 16
- Process variants: 846
- Distinct transitions: 115
- Independent verification checks: 21/21 passed

## Documentation

[Full benchmark case study](../docs/benchmarks/sepsis-case-study.md)

## Limitations

Validation applies to this dataset and the selected analytical
conventions. It does not establish universal accuracy,
clinical validity or production readiness.
