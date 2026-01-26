import json
from itertools import product

from .input.input_generator import generate_input
from .create_experiment_modifier import apply_experiment_modifiers

"""
This file provides various tools to convert the config file provided by the user
into a fully defined list of experiments that can be run.
"""

def generate_one_test(devices, test_config, test_input_path, test_suite_name=None):
    """
    Generate the experiments for a single test configuration.
    :param devices: List of devices to run the test on, possibly not all used, in JSON.
    :param test_config: The configuration for the test, in JSON.
    :param test_input_path: The path to store the input files for this test.
    :param test_suite_name: The name of the test suite (config file name without extension).
    :return: A list of fully defined experiments in JSON.
    """

    test_name = test_config["test_id"]

    # Generate the experiments, each with a different combination of parameter values.
    parameter_permutations = generate_permutations(generate_parameters(test_config, test_input_path))

    # Determine which devices are active in this test
    active_device_ids = [device['device_id'] for device in test_config.get("active_devices", [])]

    # Repeat this experiment if specified
    repetitions = test_config.get("repetitions", 1)

    # Get experiment modifiers (if any)
    modifier_names = test_config.get("experiment_modifiers", [])

    experiments = []
    idx = 1

    for permutation in parameter_permutations:
        # Generate object for each active device
        active_dev_params = []
        for device_id in active_device_ids:
            # Prepare instructions on how to connect to devices
            connection = get_connection_details(devices, device_id)
            if connection is None:
                raise ValueError(f"Device {device_id} does not have a valid connection configuration.")

            program_path = get_device_by_id(test_config["active_devices"], device_id).get("program_path", None)
            run_command = get_device_by_id(test_config["active_devices"], device_id)["run_command"]
            measurements = get_device_by_id(test_config["active_devices"], device_id).get("measurements", [])
            # Assign the general parameters, as well as the parameters specific to this device
            active_dev_params += [generate_experiment(connection, permutation, device_id, program_path, run_command, measurements)]

        experiment = {
            "test_id": test_name,
            "experiment_id": idx,
            "devices": active_dev_params
        }

        # Apply experiment modifiers (if any)
        experiment = apply_experiment_modifiers(experiment, modifier_names, test_suite_name)

        for _ in range(repetitions):
            experiment["experiment_id"] = idx
            experiments.append(experiment.copy())
            idx += 1

    return experiments

def generate_parameters(test_config, test_input_path):
    """
    Generates a list of lists of each parameter permutation (SingleInput) for this test.
    """
    inputs = []

    # Get test-wide parameters
    global_parameters = test_config.get("global_parameters", [])
    for param in global_parameters:
        inputs += [generate_input(param, None, test_input_path)]
    
    # For each device, get the parameters
    for device in test_config.get("active_devices", []):
        device_id = device["device_id"]
        
        # Get the parameters for this device
        device_parameters = device.get("device_parameters", [])
        for param in device_parameters:
            inputs += [generate_input(param, device_id, test_input_path + "/dev_" + str(device_id))]

    all_values = []
    for input in inputs:
        all_values += [input.generate_all_values()]

    return all_values

def generate_permutations(inputs):
    """
    Generate all permutations of the provided inputs.
    :param inputs: A list of lists, where each inner list contains the permutations of a
    single input.
    :return: A list of sets, where each set is a unique combination of inputs.
    """
    if not inputs:
        return []
    
    # Remove empty arrays from inputs
    inputs = [i for i in inputs if i]

    permutations = []
    for combination in product(*inputs):
        permutations.append(set(combination))
    return permutations

def generate_experiment(connection_config, parameters, device_id, program_path, run_command, measurements):
    """
    Generate a single experiment object with the given connection configuration and parameters.
    :param connection_config: The connection configuration for the device.
    :param parameters: The parameters for the experiment, in SingleInput. Parameters for other devices may be present.
    :param device_id: The ID of the device for which this experiment is being generated.
    :param run_command: The command to run the experiment on the device.
    :param measurements: The measurements to perform during the experiment.
    :return: A dictionary representing the experiment.
    """

    parameters_json = []
    for param in parameters:
        if param.device == device_id or param.device is None:
            # Add this parameter to this device
            input = param.get_json()
            parameters_json.append(input)
    experiment = {
        "device_id": device_id,
        "connection": connection_config,
        "program_path": program_path,
        "run_command": run_command,
        "inputs": parameters_json,
        "measurements": measurements
    }

    return experiment

def get_connection_details(devices, device_id):
    # Get connection details for the device
    device = next((d for d in devices if d["device_id"] == device_id), None)
    if device and 'connection' in device:
        return device["connection"]

def get_device_by_id(devices, device_id):
    """
    Get a device by its ID from the list of devices.
    :param devices: List of devices in JSON.
    :param device_id: The ID of the device to find.
    :return: The device object if found, None otherwise.
    """
    for device in devices:
        if device["device_id"] == device_id:
            return device