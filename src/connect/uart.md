# UART connection

The SSH Connection requires the following connection details in the config file:
- `port`: The port to which the device is connected. On Unix systems something like `/dev/ttyUSB0`, on Windows something like `COM1`.
- `baudrate`: The baudrate to communicate at. Property of the hardware device.
- `input_command`: The command to send to one parameter to the device.
- `output_command`: The command to request the device to return one measurement.
- `accept_command`: The command sent by the device to signal correct processing of an input.
- `cancel_command`: The command sent by the device to signal incorrect processing of an input. The experiment should be stopped.
- `clear_command`: The command sent to the device to clear the memory used by the given name. If left empty or is absent, the command will not be sent.

## Inputs/parameters
Input values for the program are given as follows: `<input_command> <input_name> <input_value>`. For example, `INP my_int 5`.
The software supporting the main application must handle these inputs and store them appropriately.
Upon processing, the `accept_command` needs to be returned. In case of problems, `cancel_command` should be returned. Any other messages are ignored.

Note that, especially on memory constrained devices, it is important to keep the commands and input names as short as possible. Also note that these should not clash with any commands used by measurements, or with any other output from the device.

## Outputs/measurements
Measurement values can be retrieved as follows: `<output_command> <measurement_name>`. For example `OUT time`.
The measurement_name is specified by the measurement module. After returning the data, the device should terminate using `accept_command`.

## Clearing data
The framework will issue commands to clear data. For example, `CLR my_int` or `CLR time`.
Depending on the implementations this may be ignored (e.g., if a variable will be overwritten later anyway). In this case do not configure the command.