#!/usr/bin/env python3

import os
import sys
import json
import jsonschema
from tqdm import tqdm

from .test_generator import generate_one_test
from .experiment_execution import execute_experiment

def main():
    # Program root
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Get configuration file
    if len(sys.argv) > 1:
        config_filename = os.path.basename(sys.argv[1])
        if not os.path.exists(os.path.join(root, "config", config_filename)):
            print(f"Configuration file '{config_filename}' not found in 'config/' directory.")
            exit(1)
        validate_config(config_filename, root)
    else:
        config_filename = select_configuration(root)
        validate_config(config_filename, root)

    # Parse the configuration file
    experiment_path = generate_experiments(config_filename)
    
    # Extract experiments, run them one by one
    experiments = load_experiments(experiment_path)

    test_suite_name = os.path.splitext(config_filename)[0]
    for experiment in tqdm(experiments):
        tqdm.write(f"Running experiment: {experiment['test_id']} ({experiment['experiment_id']})")
        measurement_path = os.path.join(root, "files", test_suite_name, "measurements", experiment["test_id"], str(experiment["experiment_id"]))
        os.makedirs(measurement_path, exist_ok=True)
        output = execute_experiment(experiment["devices"], measurement_path, experiment["experiment_id"])
        experiment_result = {
            "test_id": experiment["test_id"],
            "experiment_id": experiment["experiment_id"],
            "devices": output
        }
        # Append to this test's output file
        append_output(os.path.join(root, "files", test_suite_name, "outputs"), experiment["test_id"], experiment_result)
        # Append to the test suite's output file
        append_output(os.path.join(root, "files"), test_suite_name, experiment_result)

def select_configuration(root):
    """
    Make the user select a configuration file from the 'config/' directory.
    The user will be prompted to select a configuration file by number.
    :return: The selected configuration file name.
    """
    # Find all JSON configuration files in the 'config/' directory
    config_dir = os.path.join(root, "config")
    configs = [f for f in os.listdir(config_dir) if f.endswith(".json")]
    # Remove 'schema.json' from the list of configs if present
    configs = [f for f in configs if f != "schema.json"]

    if not configs:
        print("No configuration files found in 'config/' directory.")
        exit(1)

    # Show available configuration files
    print("Available configuration files:")
    for idx, cfg in enumerate(configs, 1):
        print(f"{idx}: {cfg}")

    # Prompt user to select a configuration file
    while True:
        try:
            choice = int(input("Select a configuration file by number: "))
            if 1 <= choice <= len(configs):
                selected_config = configs[choice - 1]
                break
            else:
                print("Invalid selection. Try again.")
        except ValueError:
            print("Please enter a valid number.")

    return selected_config

def validate_config(config_filename, root):
    # Open the JSON Schema
    schema_path = os.path.join(root, "config", "schema.json")
    config_path = os.path.join(root, "config", config_filename)

    print(f"Validating '{config_path}' against schema '{schema_path}'...")
    with open(config_path, "r") as f:
        config_data = json.load(f)

    with open(schema_path, "r") as f:
        schema = json.load(f)

    # Validate the selected configuration file against the schema
    try:
        jsonschema.validate(instance=config_data, schema=schema)
    except jsonschema.ValidationError as e:
        print(f"Configuration file '{config_filename}' is invalid:\n{e.message}")
        print(f"Path: {' -> '.join(str(p) for p in e.absolute_path) if e.absolute_path else 'root'}")
        exit(1)


def generate_experiments(config_filename):
    """
    Generate experiments based on the configuration.
    This function will read the configuration file and generate experiments accordingly.
    """

    # Check if the experiment file already exists
    experiment_path = os.path.join(os.path.dirname(__file__), "..", "config", "experiments", config_filename)
    if os.path.exists(experiment_path):
        print(f"Warning: Experiment file '{experiment_path}' already exists.")
        choice = input("Do you want to continue without updating this file? (y/n): ").strip().lower()
        if choice == 'y':
            print("Continuing without updating the experiment file.")
            return experiment_path
        else:
            print("Will not update an existing experiment file. Please remove it manually first.")
            exit(1)

    # Load the configuration file
    config_path = os.path.join(os.path.dirname(__file__), "..", "config", config_filename)
    with open(config_path, "r") as f:
        config_data = json.load(f)
    devices = config_data["devices"]
    tests = config_data["tests"]

    # Generate experiments based on the configuration
    experiments = []
    test_suite_name = os.path.splitext(config_filename)[0]
    for test in tests:
        test_input_path = os.path.join(os.path.dirname(__file__), "..", "files", test_suite_name, "inputs", test["test_id"])
        experiments += generate_one_test(devices, test, test_input_path, test_suite_name)

    with open(experiment_path, "w") as out_f:
        # Write the experiments to a file, one line per experiment
        string = json.dumps(experiments)
        string = string.replace("\n", "") # Remove newlines for compactness
        string = string.replace("{\"test_id\":", "\n{\"test_id\":") # Add newlines between experiments
        # Add newline before the closing ]
        if string.endswith("]"):
            string = string[:-1] + "\n]"
        out_f.write(string)

    return experiment_path

def load_experiments(experiment_path):
    """
    Load experiments from the specified file.
    :param experiment_filename: The name of the experiment file to load.
    :return: A list of experiments.
    """
    if not os.path.exists(experiment_path):
        print(f"Experiment file '{experiment_path}' does not exist.")
        return []

    with open(experiment_path, "r") as f:
        experiments = json.load(f)

    return experiments

def append_output(path, test_suite_name, experiment_output):
    output_file = os.path.join(path, f"{test_suite_name}.json")
    if os.path.exists(output_file):
        with open(output_file, "r") as f:
            try:
                data = json.load(f)
                if not isinstance(data, list):
                    data = []
            except json.JSONDecodeError:
                data = []
    else:
        data = []

    data.append(experiment_output)

    # Ensure the directory exists
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # Write the data to the output file
    with open(output_file, "w") as f:
        string = json.dumps(data)
        # Write the experiments to a file, one line per experiment
        string = string.replace("\n", "") # Remove newlines for compactness
        string = string.replace("{\"test_id\":", "\n{\"test_id\":") # Add newlines between experiments
        # Add newline before the closing ]
        if string.endswith("]"):
            string = string[:-1] + "\n]"
        f.write(string)

if __name__ == "__main__":
    main()
