# IoT Testing Framework

## Usage

1. Clone this repository and its submodules (`git clone --recurse-submodules -j8`).
1. Set up a venv and install the required packages.
    ```bash
    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```
1. Define your test cases in a config file. See [config](config/README.md) for details.
1. If necessary, add any custom test functions (e.g., input generators, measurements, connection types) in Python, and give them a unique name to use in the config file.
1. Run the main program.
    ```bash
    python -m src.main
    ```
1. The test cases will be converted into a list of experiments, which will be executed one after the other.
1. For each experiment, the framework
   - Transfers the inputs to the devices
   - Starts the requested measurements
   - Starts the program under test
   - Waits for the program to complete
   - Retrieves and processes the measurements
   - Writes the outcomes to file