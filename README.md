# Open Process Intelligence (OPI)

[![CI](https://github.com/S4Good/open-process-intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/S4Good/open-process-intelligence/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![License](https://img.shields.io/badge/License-AGPL--3.0-orange)
![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)
![Status](https://img.shields.io/badge/status-alpha-yellow)

Open-source, local-first process intelligence for everyone.

## Mission

Make process intelligence accessible to small businesses,
developers, researchers, and analysts without expensive
enterprise software or mandatory cloud subscriptions.

## Features

- Event log validation and normalization
- Automatic process discovery
- Directly Follows Graphs (DFG)
- Process variant analysis
- Throughput time analysis
- Potential bottleneck detection
- Process visualization
- Structured JSON reporting

## Technology Stack

- Python
- Pandas
- DuckDB
- PM4Py
- Graphviz
- Apache Parquet
- Pytest

## Architecture

OPI separates its reusable analytical engine from
industry-specific demonstration projects.

- src/opi: Core process intelligence library
- src/itsm: IT service management demonstration
- examples: Library usage examples
- tests: Automated functional tests
- reports: Analytical outputs

## Verified Demonstration

- 10,000 synthetic IT incidents
- 70,000 source audit records
- 50,000 process events
- 28 passing automated tests

## Roadmap

- Generic CSV and Excel import
- Interactive Process Explorer
- Advanced process analytics
- Conformance checking
- Object-centric process mining
- Business object modeling
- Process automation
- PyPI distribution
- Standalone desktop application

## Principles

- Local-first processing
- Data privacy
- Transparent analytics
- Vendor independence
- Open-source development

## Project Status

Early development (v0.1.0).
Not yet published on PyPI or ready for production use.

## Author

Shahrukh Khan

## License

Open Process Intelligence is licensed under the GNU Affero General Public License v3.0 or later (AGPL-3.0-or-later). See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for details.
