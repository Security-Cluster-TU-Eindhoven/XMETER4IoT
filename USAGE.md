# IoT Testing Framework - Usage Guide

This guide helps you use the IoT Testing Framework to systematically test your IoT application across different parameters and devices. We'll walk through the key concepts, design decisions, and implementation steps.

## Table of Contents

1. [Framework Concept](#framework-concept)
2. [Configuration](#configuration)
3. [Inputs](#inputs)
4. [Experiment Modifiers](#experiment-modifiers)
5. [Measurements](#measurements)
6. [Output Structure](#output-structure)
7. [Common Pitfalls](#common-pitfalls)

---

## Framework Concept

### How It Works

The IoT Testing Framework automates the process of testing IoT applications by:

1. **Accepting a declarative configuration** of your tests, devices, parameters, and measurements
2. **Generating experiments** by creating all combinations (Cartesian product) of parameters
3. **Executing each experiment** on your devices with automated measurement collection
4. **Storing results** in a structured format for analysis

### Architecture Overview

```
Your Application
       ↓
Configuration File (config/)
       ↓
Test Generator (creates experiment permutations, config/experiments/)
       ↓
Experiment Executor
    ├─ Connections (SSH/UART)
    ├─ Inputs (parameters to your app)
    └─ Measurements (RAM, power, custom metrics)
       ↓
Output Files (results/)
```

### Core Components

- **Devices**: Physical or virtual machines running your application (connected via SSH or UART)
- **Tests**: Logical test suites that define a set of experiments to run
- **Experiments**: Individual runs of your application with specific parameter combinations
- **Inputs**: Parameter values passed to your application
- **Measurements**: Data collected during experiment execution (RAM usage, power consumption, timing, etc.)

### Your Application's Role

Your application reads inputs from the device's `/tmp` directory (or serial port for UART) and performs some computation or protocol. The framework:
- Transfers inputs to the device before execution
- Runs your application with a specified command
- Collects measurements during execution
- Cleans up temporary files after execution

Your application doesn't need to know about the framework: it simply reads inputs and produces results.

---

## Configuration

### Quick Start

A configuration file (`config/my_test.json`) defines what to test:

```json
{
    "devices": [ ... ],
    "tests": [ ... ]
}
```

For complete configuration options, see [`config/README.md`](config/README.md).

### Tests vs. Experiments: Making Design Choices

It's important to understand the distinction:

- **Test**: A test suite with a consistent experimental design. All devices run with the same global parameters and parameter combinations.
- **Experiment**: A single run with a specific parameter combination and repetition.

#### When to Create Separate Tests

Create separate tests when:

1. **Different parameter ranges** - You want to test different parameter spaces
   ```json
   {
       "test_id": "small_scale_test",
       "global_parameters": [
           {"name": "scale", "type": "integer", "value": 10}
       ],
       "active_devices": [ ... ]
   },
   {
       "test_id": "large_scale_test",
       "global_parameters": [
           {"name": "scale", "type": "integer", "value": 1000}
       ],
       "active_devices": [ ... ]
   }
   ```

2. **Different device sets** - You want to test with different combinations of devices
   ```json
   {
       "test_id": "single_device_test",
       "active_devices": [{"device_id": 1, ...}]
   },
   {
       "test_id": "multi_device_test",
       "active_devices": [{"device_id": 1, ...}, {"device_id": 2, ...}]
   }
   ```

3. **Different measurements** - You want to measure different things
   ```json
   {
       "test_id": "power_profile_test",
       "measurements": [{"name": "ppk2"}, {"name": "power_analysis"}]
   },
   {
       "test_id": "performance_test",
       "measurements": [{"name": "ram"}, {"name": "framework_time"}]
   }
   ```

#### Using the Same Test with Different Code Versions

The framework supports two approaches for testing different code versions:

**Option 1: Using `program_path` (Recommended)**
_Note: This feature is NOT available for UART connections._

Use `program_path` to upload different application versions before each test:

```json
{
    "test_id": "version_comparison",
    "active_devices": [
        {
            "device_id": 1,
            "program_path": "projects/myapp",
            "run_command": "program/myapp/run.sh",
            ...
        }
    ]
}
```

The framework will:
- Upload the directory specified in `program_path` to the device (at `/tmp/program/`)
- Replace `{program_path}` in your `run_command` with the actual path
- Use different code for each experiment by replacing the directory before running

**Option 2: Using Input Flags for Code Functionality**

Instead of separate tests or compile flags, use input parameters as runtime flags to enable/disable specific code paths within the same application binary:

```json
{
    "test_id": "feature_toggle_test",
    "device_parameters": [
        {
            "name": "enable_feature_a",
            "type": "boolean",
            "values": [true, false]
        },
        {
            "name": "enable_feature_b",
            "type": "boolean",
            "values": [true, false]
        }
    ]
}
```

Your application reads these flags from input files and conditionally executes code paths.

**Option 3: Manually change code**

Split the experiments that need different code into separate test files, such that you can manually deploy other code on the device between tests.

---

## Inputs

### Overview

Inputs are parameter values passed to your application. The framework handles four types:

| Type | Use Case | Example |
|------|----------|---------|
| **Single Value** | Constant parameter | `{"name": "server_ip", "value": "192.168.1.1"}` |
| **Array** | Test multiple discrete values | `{"name": "mode", "values": ["fast", "safe", "balanced"]}` |
| **Step Range** | Test a numeric sequence | `{"name": "buffer_size", "start_value": 1, "step_value": 1, "stop_value": 10}` |
| **Generator Function** | Programmatically generate values | `{"name": "test_data", "generator": "MyApp.generate_inputs", "file": true}` |

### Parameter Combinations (Cartesian Product)

When you specify multiple inputs with multiple values **within one test**, the framework creates **all combinations** as experiments:

```json
{
    "device_parameters": [
        {
            "name": "algorithm",
            "type": "string",
            "values": ["A", "B", "C"]  // 3 values
        },
        {
            "name": "buffer_size",
            "type": "integer",
            "values": [10, 100, 1000]  // 3 values
        }
    ]
}
```

This creates **3 × 3 = 9 experiments**, one for each combination:
- (A, 10), (A, 100), (A, 1000)
- (B, 10), (B, 100), (B, 1000)
- (C, 10), (C, 100), (C, 1000)

### How Your Application Reads Inputs

For SSH connections, your application reads input files from `/tmp`. The filename equals the `"name"` specified in the config file.

**Python example:**
```python
# Read a single input parameter
with open('/tmp/depth.in', 'r') as f:
    depth = int(f.read().strip())
print(f"Testing with depth={depth}")
```

For UART connections, you will receive these inputs from the framework using the `"input_command"` specified in the config file (see [uart.md](src/connect/uart.md)).


### Programmatically Generating Inputs

For complex input generation (e.g., test data, workloads), create an input generator class.

#### Step-by-Step Guide

**1. Create a Python file in `src/modules/application/`:**

```python
# src/modules/application/myapp.py

from ...input.input_function import InputFunction

class GenerateTestData(InputFunction):
    """
    Generate test data files for the application.
    Extends InputFunction to produce input values for experiments.
    """
    
    def __init__(self, input_path):
        """
        Initialize the generator.
        
        :param input_path: Directory where generated files should be stored
        """
        super().__init__(input_path)
    
    def generate(self):
        """
        Generate test data files.
        
        :return: List of file paths to the generated data
        """
        import os
        
        # Create the input directory if it doesn't exist
        os.makedirs(self._input_path, exist_ok=True)
        
        # Generate your data
        file_paths = []
        for dataset_size in [100, 1000, 10000]:
            filename = os.path.join(self._input_path, f'data_{dataset_size}.txt')
            
            # Generate or fetch your test data
            with open(filename, 'w') as f:
                for i in range(dataset_size):
                    f.write(f"{i}\n")
            
            file_paths.append(filename)
        
        return file_paths
```

See [`src/modules/application/example_app.py`](src/modules/application/example_app.py) for a complete example.

**2. Register the class in `src/input/create_input_function.py`:**

```python
from ..modules.application.myapp import GenerateTestData as myapp_generate_test_data

input_functions = {
    "ExampleApp.generate_inputs": example_app_generate_messages,
    "MyApp.generate_test_data": myapp_generate_test_data,  # Add your class here
}
```

**3. Use it in your configuration:**

```json
{
    "device_parameters": [
        {
            "name": "test_data",
            "type": "string",
            "generator": "MyApp.generate_test_data",
            "file": true
        }
    ]
}
```

The `"file": true` flag tells the framework:
- Store generated values as files (not inline strings)
- Transfer the contents of the file instead of the file path
- Your application reads from the file path

#### Important Considerations

- **Input storage**: Generated files are stored in this respository in `files/{test_suite}/inputs/{test_id}/dev_{device_id}/`
- **Performance**: Generator functions run once at test start, then results are reused
- **File handling**: If `"file": false`, the generator output is passed as a string value
- **Naming convention**: Use your application name as a prefix: `MyApp.function_name`
- **Class structure**: Your generator class must extend `InputFunction` and implement the `generate()` method

### Input Types Detail

For more information on each input type, see:
- [Single Values](config/README.md) - Constant parameters
- [Array Values](config/README.md) - Multiple discrete values
- [Step Ranges](config/README.md) - Numeric sequences

---

## Experiment Modifiers

### Overview

Experiment Modifiers provide a powerful API to directly interact with and transform experiment definitions after they are generated. They allow you to programmatically modify any aspect of an experiment before execution.

Use cases include:
- **Synchronizing inputs** between multiple devices (e.g., making sure a client sends to the same server address)
- **Adding computed parameters** based on other parameters
- **Modifying run commands** dynamically
- **Implementing complex experimental logic** that can't be expressed declaratively

### How It Works

1. After the framework generates all parameter permutations for a test, it passes each experiment through the registered modifiers
2. Modifiers are applied **in the order specified** in the configuration array
3. Each modifier receives the complete experiment dictionary and returns a (potentially modified) version
4. The modified experiment is then executed by the framework

```
Parameter Permutation → Experiment Dict → Modifier 1 → Modifier 2 → ... → Execution
```

### Experiment Dictionary Structure

When implementing a modifier, you receive the full experiment dictionary:

```python
{
    "test_id": "my_test",
    "experiment_id": 1,
    "devices": [
        {
            "device_id": 1,
            "connection": {"type": "ssh", "host": "192.168.1.10", ...},
            "program_path": "projects/myapp",
            "run_command": "./run.sh",
            "inputs": [
                {"name": "depth", "value": 5, "file": false},
                {"name": "data", "value": "/path/to/data.txt", "file": true}
            ],
            "measurements": [{"name": "ram", "frequency": 1}]
        },
        {
            "device_id": 2,
            "connection": {"type": "ssh", "host": "192.168.1.11", ...},
            ...
        }
    ]
}
```

You can modify any part of this structure. Validity of the output is your responsibility.

### Step-by-Step Guide

**1. Create the modifier class:**

Create a file in `src/modules/application/` (e.g., `myapp.py`):

```python
from ...experiment_modifier import ExperimentModifier

class SyncServerAddress(ExperimentModifier):
    """
    Synchronizes the server address input across all client devices.
    Takes the server's connection host and adds it as an input to all clients.
    """
    
    def __init__(self):
        """
        Initialize the modifier.
        Override if you need configuration.
        """
        super().__init__()
    
    def modify(self, experiment):
        """
        Modify the experiment by synchronizing server addresses.
        
        :param experiment: The complete experiment dictionary
        :return: Modified experiment dictionary
        """
        # Find the server device (device_id = 1 in this example)
        server_device = None
        for device in experiment["devices"]:
            if device["device_id"] == 1:
                server_device = device
                break
        
        if server_device is None:
            return experiment  # No server found, return unchanged
        
        # Get the server's IP from its connection config
        server_ip = server_device["connection"].get("host", "localhost")
        
        # Add server_ip as an input to all other devices (clients)
        for device in experiment["devices"]:
            if device["device_id"] != 1:
                # Add the server address input
                device["inputs"].append({
                    "name": "server_address",
                    "value": server_ip,
                    "file": False
                })
        
        return experiment
```

**2. Register the modifier:**

Edit `src/create_experiment_modifier.py`:

```python
from .modules.application.myapp import SyncServerAddress

experiment_modifiers = {
    "MyApp.sync_server_address": SyncServerAddress,
}
```

**3. Use in configuration:**

```json
{
    "test_id": "client_server_test",
    "repetitions": 5,
    "experiment_modifiers": ["MyApp.sync_server_address"],
    "global_parameters": [...],
    "active_devices": [...]
}
```

### Chaining Multiple Modifiers

You can apply multiple modifiers in sequence:

```json
{
    "experiment_modifiers": [
        "MyApp.sync_server_address",
        "MyApp.add_timestamp",
        "MyApp.configure_logging"
    ]
}
```

Modifiers are applied **left-to-right**. Each modifier receives the output of the previous one.

### Advanced Example: Cross-Device Input Synchronization

Here's a more complex example that syncs inputs between devices:

```python
from ...experiment_modifier import ExperimentModifier

class SyncInputsAcrossDevices(ExperimentModifier):
    """
    Copies specific inputs from one device to another.
    Useful when a client needs to know what data the server is expecting.
    """
    
    def __init__(self):
        super().__init__()
        # Configuration: (source_device_id, target_device_id, input_names)
        self.sync_rules = [
            (1, 2, ["expected_key", "session_id"]),  # Copy from device 1 to device 2
        ]
    
    def modify(self, experiment):
        devices_by_id = {d["device_id"]: d for d in experiment["devices"]}
        
        for source_id, target_id, input_names in self.sync_rules:
            if source_id not in devices_by_id or target_id not in devices_by_id:
                continue
            
            source = devices_by_id[source_id]
            target = devices_by_id[target_id]
            
            for input_name in input_names:
                # Find the input in the source device
                for inp in source["inputs"]:
                    if inp["name"] == input_name:
                        # Add a copy to the target device
                        target["inputs"].append(inp.copy())
                        break
        
        return experiment
```

### Key Considerations

- **Validation**: The framework does not validate modifier output. Ensure your modified experiment is valid.
- **Idempotency**: Design modifiers to be idempotent if possible (running twice produces the same result).
- **Order matters**: If modifier B depends on changes from modifier A, list A first in the array.
- **Debugging**: Check `config/experiments/{config}.json` to see the final experiment definitions after modifiers are applied.
- **Naming convention**: Use `ApplicationName.modifier_name` for application-specific modifiers.

---

## Measurements

### Overview

Measurements collect data during experiment execution. For ease of use, we distinguish two types of measurments: generic (i.e., reusable) measurements and custom application-specific (i.e., only for testing a single application) measurements.

### Measurement Lifecycle

Understanding when each method is called helps you implement measurements correctly:

```
1. __init__()           ← Create measurement, configure hardware (no device yet)
   ↓
2. set_device()         ← Framework provides device connection (automatic)
   ↓
3. prepare()            ← Set up monitoring (device available)
   ↓
4. during_run()         ← Run in parallel during experiment
   ↓
5. after_run()          ← Finalize/stop monitoring
   ↓
6. get_measurement()    ← Retrieve data (may retry on failure)
   ↓
7. get_clean_output()   ← Format for results JSON
```

### Step-by-Step Example

Let's create a measurement that tracks the application's response time:

**1. Create the measurement class:**

Create `src/modules/application/myapp.py` with a measurement class:

```python
from ...measurement import Measurement

class MeasureResponseTime(Measurement):
    """
    Measures the response time of the application by reading
    a timestamp written by the application to a file.
    """
    
    def __init__(self, config, device_id, experiment_id):
        """
        Initialize the measurement.
        
        At this point, the device connection is NOT yet established.
        This is where you configure external hardware (like PPK2 power meters).
        
        :param config: Measurement configuration from config.json
        :param device_id: ID of the device being measured
        :param experiment_id: ID of the current experiment
        """
        super().__init__(config, device_id, experiment_id)
        # Store any configuration options
        self.output_file = config.get("output_file", "response_time.txt")
    
    def prepare(self):
        """
        Set up the measurement before the experiment runs.
        
        Now the device connection IS available via self._device.
        You can:
        - Create necessary files on the device
        - Set up monitoring
        - Configure the application
        """
        # Example: Signal the app to enable timing output
        self._device.copy_to("enable_timing", "1", is_file=False)
    
    def during_run(self):
        """
        Execute during the experiment (in parallel).
        
        Keep this lightweight to avoid overhead.
        Most measurements leave this empty.
        """
        # Example: Could do real-time monitoring here, but usually not needed
        pass
    
    def after_run(self):
        """
        Clean up after the experiment finishes.
        
        Example uses:
        - Stop background monitoring processes
        - Finalize log files
        - Signal the app to stop writing data
        """
        # Example: Stop timing measurement
        self._device.copy_to("enable_timing", "0", is_file=False)
    
    def get_measurement(self, output_path):
        """
        Retrieve the measurement data from the device.
        
        This is where you:
        - Copy result files from the device
        - Parse measurement data
        - Validate the results
        
        Return True if successful, False if the measurement should be retried.
        (Failed measurements trigger a full experiment retry)
        
        :param output_path: Directory to store measurement files
        :return: True if successful, False otherwise
        """
        try:
            # Copy the timing output from the device
            self._time_data = self._device.copy_from(self.output_file)
            return True
        except Exception as e:
            print(f"Error retrieving response time: {e}")
            return False
    
    def get_clean_output(self, output_path):
        """
        Format the measurement for storage in results.
        
        This creates the final output that will appear in results JSON.
        
        :param output_path: Directory where measurement data was stored
        :return: Dictionary containing the measurement config + "output" field
        """
        if not hasattr(self, '_time_data'):
            raise ValueError("Measurement not retrieved. Call get_measurement first.")
        
        # Parse the timing data
        response_time = float(self._time_data.strip())
        
        # Return config + measurement result
        output = self._config.copy()
        output['output'] = response_time
        return output
```

**2. Register the measurement:**

Edit `src/create_measurement.py` to register your new measurement:

```python
from .modules.generic.powertop import PowerTopMeasurement
from .modules.application.myapp import MeasureTime, MeasureResponseTime  # Add your class
from .modules.generic.ram import RAMMeasurement
from .modules.generic.framework_time import FrameworkTimeMeasurement
from .modules.generic.ppk2 import PPK2Measurement

measurements = {
    "ExampleApp.time_measurement": example_app_time,
    "MyApp.response_time": MeasureResponseTime,  # Add your measurement here
    
    "powertop": PowerTopMeasurement,
    "ram": RAMMeasurement,
    "framework_time": FrameworkTimeMeasurement,
    "ppk2": PPK2Measurement
}
```

**3. Use in configuration:**

```json
{
    "measurements": [
        {
            "name": "MyApp.response_time",
            "output_file": "response_time.txt"
        },
        {
            "name": "ram",
            "frequency": 1
        }
    ]
}
```

### Key Concepts

#### Device Connection in __init__()

The `__init__()` method is called **before** device connection. This is intentional and important for measurements like PPK2 that need to power the device before SSH/UART connection is established.

If your measurement needs the device, use it in `prepare()` instead, where `self._device` is available.

#### Retry on Failure

If `get_measurement()` returns `False`, the entire experiment is retried. This is essential because:
- Some measurements (like `powertop`) occasionally fail
- The framework guarantees all measurements succeed or the experiment is retried
- Your code should validate and return False if data is incomplete

#### File vs. Value Output

- **Small data**: Return the value in `output` field
  ```python
  output = self._config.copy()
  output['output'] = 42.5
  return output
  ```

- **Large data**: Store to filesystem and return path
  ```python
  import shutil
  result_file = os.path.join(output_path, "measurement_data.csv")
  shutil.copy(self._temp_file, result_file)
  output = self._config.copy()
  output['output'] = result_file
  return output
  ```

#### Naming Convention

- **Generic measurements**: Use simple names like `ram`, `powertop`
- **Application-specific**: Use prefix `ApplicationName.feature_name`
  - `MyApp.response_time`
  - `MyApp.throughput`
  - `DataProcessor.memory_peak`

### Creating a Documentation File

For your custom **generic** measurements, create a markdown file (e.g., `src/modules/application/myapp_measurements.md`) documenting:

- What is measured
- How it works
- Prerequisites
- Configuration options
- Output

---

## Output Structure

### File Organization

After running tests, results are organized as follows:

```
files/
├── my_config/                          # Named according to your config file
│   ├── inputs/
│   │   └── test_id_1/
│   │       └── dev_1/
│   │           ├── parameter1.in
│   │           └── parameter2.in
│   ├── measurements/
│   │   └── test_id_1/
│   │       └── experiment_1/
│   │           ├── dev_1/
│   │           │   ├── measurement1_data.txt
│   │           │   └── measurement2_data.txt
│   │           └── dev_2/
│   │               └── measurement1_data.txt
│   └── outputs/
│       ├── my_config.json              # Overall results
│       └── test_id_1.json              # Results for this test
```

### Key Points

- **One result file per test** in `outputs/test_id.json`
- **One aggregated result file** in `outputs/my_config.json` (combines all tests)
- **Input files** stored alongside configuration for reproducibility
- **Large measurement files** stored in measurements directory with path reference in JSON
- **Experiment structure** mirrors the config structure for easy correlation

---

## Common Pitfalls

### Experiment file not auto-overwritten

**Problem**: You run a test multiple times and see old experiments mixed with new ones.

**Cause**: The generated experiment file is NOT automatically overwritten. It's located at:
```
config/experiments/{config_name}.json
```

**Solution**: Delete old experiment files before running new tests:
```bash
rm config/experiments/my_config.json
python -m src.main
```