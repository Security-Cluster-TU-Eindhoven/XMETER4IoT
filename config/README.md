# Config file structure

The JSON config file contains at the top level an object with a `devices` array and a `tests` array.

See the [example configuration](example.json), showing most options in practice.

## Devices object
All devices that are used in at least one of the tests must be defined in the `devices` array.

* `device_id`: Unique identifier for the device. This is used to reference the device in the `active_devices` array of a test.
* `connection`: The connection string to the device. This is used to connect to the device for running the tests. The configuration options depend on the connection type. See [ssh.md](../src/connect/ssh.md) and [uart.md](../src/connect/uart.md).

---

## Test object
* `test_id`: Unique identifier for the test sequence.
* `repetitions`: Number of repetitions with the same parameter set.
  > **Note:** If you want repetitions with different parameters, define an unused parameter that steps through the required number of repetitions.
* `global_parameters`: Array containing the global parameters (equal for all devices) for the test. See [parameters](#parameters-object) for details.
* `active_devices`: Array containing the device(s) used in this test. See [active_devices](#active_devices-object) for details.

### Parameters object
* `name`: Name of the parameter, to be recognized in the test script
* `type`: Type of the parameter. Currently supported: `int`, `float`, `string`

There are several options for defining parameters:
* Single values are constant parameter during this test.
   * `value`: The value of the parameter.
* An array of single values will test each value once.
   * `values`: An array of values to be used as parameters.
* A sequence of numbers, supported for `int` and `float` types.
   * `start_value`: The start value of the sequence
   * `step_value`: The step size for the sequence.
   * `stop_value`: The end value of the sequence.
* A generator function. Specify a function that generates the required values.
   * `function`: The name of the function to be used for generating the values.
   * `file`: For large outputs, set this to `true`. This will read the path and transfer the corresponding file, rather than transfer the string of the path.

### Active_devices object
* `device_id`: Identifier for the device. As defined in the `devices` object.
* `program_path`: An _optional_ parameter that copies a folder or executable from the framework host to the device before starting execution. This allows for custom code per test. Not supported for all connection types.
* `device_parameters`: Array containing the parameters for _only_ this device. The parameters can be defined as described in [parameters](#parameters-object).
* `run_command`: The command to start the experiment on the device.
* `measurements`: An array of objects that define the measurements to be taken during the test. Each object has a `name`. And may have more values to configure the measurement.

---

## Example configuration

This example configuration highlights most of the different features available in configurations

```json
{
    "devices": [
        {
            "device_id": 1,
            "connection": {
                "type": "SSH",
                "host": "192.168.1.101",
                "port": 22,
                "username": "user",
                "password": "password123"
            }
        },
        {
            "device_id": 2,
            "connection": {
                "type": "UART",
                "path": "/dev/ttyUSB0",
                "baudrate": 115200,
                "input_command": "INP",
                "output_command": "OUT",
                "accept_command": "OK",
                "cancel_command": "ERR"
            }
        }
    ],
    "tests": [
        {
            "test_id": "test_1_client",
            "repetitions": 10,
            "global_parameters": [
                {
                    "name": "param1",
                    "type": "string",
                    "value": "value1"
                },
                {
                    "name": "param2",
                    "type": "integer",
                    "start_value": 42,
                    "step_value": 1,
                    "stop_value": 69
                },
                {
                    "name": "param3",
                    "type": "string",
                    "generator": "my_generator_function_1",
                    "file": true
                }
            ],
            "active_devices": [
                {
                    "device_id": 1,
                    "run_command": "/path/to/command.sh",
                    "device_parameters": [
                        {
                            "name": "param4",
                            "type": "float",
                            "values": [0.1, 0.2, 0.5, 0.8]
                        }
                    ],
                    "measurements": [
                        {"name": "powertop"}, {"name": "MyApp.runtime_ssh"}, {"name": "MyApp.throughput"}
                    ]
                },
                {
                    "device_id": 2,
                    "run_command": "RUN",
                    "device_parameters": [
                        {
                            "name": "param4",
                            "type": "float",
                            "value": 1.5
                        }
                    ],
                    "measurements": [
                        {"name": "MyApp.runtime_uart"}
                    ]
                }
            ]
        }
    ]
}
```