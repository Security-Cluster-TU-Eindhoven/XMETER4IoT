# Measurements

## How to add new input generator functions
1. Create a new file for your application in `src/modules/application/`.
1. Write a function that generates all values to be tested.
1. Make this function return these values as a list, or write these to files in the `input_path` parameter, and return a list of file paths.
1. Import the function in `src/input/function_input.py`.
1. Add the function to the `input_functions` map, with a unique name to be used in the config file.

## How to add new measurements
1. Create a new file in `src/modules/application/` for application specific measurements, or in `src/modules/generic/` for widely reusable measurements.
1. Write a Markdown file that describes what the measurements are, and how to set it up.
1. Extend the `Measurement` class, and implement the functions.
1. Import the new class in `src/measurement.py`.
1. Add the class to the `measurements` map, with a unique name to be used in the config file. In case of an application specific measurement, prefix the application name.

**Note:** The framework will wait until measurements are completed. To prevent infinite executions, make sure measurements either run in the background (and are killed in `after_run()`), or automatically exit at the same time as the main process.