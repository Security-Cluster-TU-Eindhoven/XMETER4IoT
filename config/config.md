# Config file structure

The JSON config file contains at the top level an object with a `devices` array and a `tests` array.

## Devices object
TODO

## Test object
* `id`: Unique identifier for the test sequence
* `repetitions`: Number of repetitions with the same parameter set
  > **Note:** If you want repetitions with different parameters, define an unused parameter that steps through the required number of repetitions.
* `parameters`: Array containing the global parameters (equal for all devices) for the test
* `active_devices`: Array containing the device(s) used in this test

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
* A generator function. Specify a function that generates the required values. This function will get a parameter integer to keep track of the value index.
    * `function`: The name of the function to be used for generating the values.

### Active_devices object
* `id`: Identifier for the device. As defined in the `devices` object.
* `parameters`: Array containing the parameters for this device. The parameters can be defined as described above.
* `run_command`: 
* `hardware_measurements`:
* `application_measurements`:
