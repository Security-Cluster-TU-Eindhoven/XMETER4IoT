# eXtensible MEasurement and benchmarking Tool for IoT (XMETER4IoT)

A comprehensive, extensible framework for systematic performance and energy evaluation of IoT applications across different devices, configurations, and workloads. Built for research-grade experimentation with built-in support for automated measurement collection, parameter space exploration, and multi-device coordination.

[TOC]

---

## Overview

XMETER4IoT reduces manual effort in IoT testing while enabling comprehensive, structured, and systematic analysis of protocols and applications on IoT devices.

- **IoT Compatibility**: Supports heterogeneous IoT hardware from single-board computers (Raspberry Pi) to constrained microcontrollers (ESP32, Zolertia Re-Mote) via SSH or UART connections, accommodating devices with limited communication, computational, or memory resources.
- **Non-Interference**: Minimizes measurement overhead through careful separation of framework operations from device execution, avoiding unnecessary operations during critical measurements like timing or power profiling.
- **Testing Automation**: Eliminates manual interaction by autonomously managing device connections, parameter space exploration (Cartesian products), experiment execution, measurement collection, and result aggregation.
- **Ease of Integration**: Accepts existing IoT projects without requiring architectural changes through declarative JSON configuration, supporting diverse communication interfaces and flexible input/measurement handling.
- **Reusability**: Provides modular, reusable components (measurements, input generators, connection types) that can be shared across projects with similar requirements.

---

## Quick Start

Install and set up the framework:

```bash
git clone --recurse-submodules -j8 <repository-url>
cd iot-testing-framework
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Then, check out the [USAGE guide](USAGE.md) for step-by-step instructions on configuring and running experiments.

---

## Architecture

### Core Components

- **Devices**: Physical or virtual machines running your application
- **Tests**: Logical test suites defining parameter space and measurements
- **Experiments**: Individual runs with specific parameter combinations
- **Inputs**: Parameters passed to your application (single values, arrays, ranges, or generated)
- **Measurements**: Data collectors (RAM, power, timing, custom metrics)
- **Experiment Modifiers**: Programmatic experiment transformations (e.g., cross-device synchronization)

### File Structure

Files used during experiments and their outputs are stored in the `files` directory:

```
files/
└── <config_name>/
    ├── inputs/              # Generated input files
    │   └── <test_id>/
    │       └── dev_<id>/
    ├── measurements/        # Large measurement data files
    │   └── <test_id>/
    │       └── <experiment_id>/
    └── outputs/             # Results JSON files
        ├── <config_name>.json      # Aggregated results
        └── <test_id>.json          # Per-test results
```

---

## Documentation

- [USAGE.md](USAGE.md) - Comprehensive usage guide with examples
- [config/README.md](config/README.md) - Configuration file reference
- [src/modules/README.md](src/modules/README.md) - Custom module development
- [src/connect/ssh.md](src/connect/ssh.md) - SSH connection setup
- [src/connect/uart.md](src/connect/uart.md) - UART connection setup

---

## Example

See the [example project](projects/example/) for a complete client-server application with multiple test configurations demonstrating:
- Multi-device experiments
- Parameter space exploration
- Custom measurements
- Docker-based deployment

Also take a look at the projects that have already been integrated with XMETER4IoT in the [projects](projects/) directory.

---

## License

[GNU General Public License v3.0 or later](LICENSE)

---

## Citation

If you use this framework in your research, please cite:

> J. J. Olthuis, D. R. George, S. Sciancalepore, N. Zannone. XMETER4IoT: Automated Protocol Evaluation Framework for Real-World IoT Systems, in: World Forum on Internet of Things (WF-IoT), IEEE, 2026.