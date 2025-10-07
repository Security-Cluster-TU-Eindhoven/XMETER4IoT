# IoT Testing Framework

## Usage

1. Clone this repository and its submodules (`git clone --recurse-submodules -j8`).
1. Set up a venv and install the required packages.
    ```bash
    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```
1. Include your project under test as a Git submodule under `projects/`. Make sure to include a README.md to explain any additional steps to run the program.
1. Define your test cases in a config file. See [config](config/README.md) for details.
1. If necessary, add any [custom test functions](src/mdoules/README.md) (i.e., input generators, measurements, connection types) in Python, and give them a unique name to use in the config file.
1. Run the main program.
    ```bash
    python -m src.main
    ```
1. The test cases will be converted into a list of experiments, which will be executed one after the other.
1. For each experiment, the framework follows these phases:
   1. **Initialization**: Creates all measurements (e.g., PPK2 powers devices if configured).
   1. **Connection Establishment**: Establishes device connections (SSH/UART to DUT).
   1. **Input Loading**: Copies the experiment inputs to the device.
   1. **Preparation**: Prepares measurements (e.g., sets up RAM or powertop monitoring).
   1. **Execution**: Runs the program under test in parallel with measurements.
   1. **Measurement Termination**: Finalizes measurements after execution.
   1. **Retrieval**: Retrieves and processes measurement data (with retries on failure).
   1. **Cleanup**: Removes temporary files and cleans up connections.