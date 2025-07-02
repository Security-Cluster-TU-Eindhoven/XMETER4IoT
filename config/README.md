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
* `device_parameters`: Array containing the parameters for _only_ this device. The parameters can be defined as described in [parameters](#parameters-object).
* `run_command`: The command to start the experiment on the device.
* `hardware_measurements`: An array of objects that define the hardware/system measurements to be taken during the test. Each object has a `name`. And may have more values to configure the measurement.
* `application_measurements`: An array of objects that define measurements for the specific application under test. Each object has a `name` and may have additional values to configure the measurement.
