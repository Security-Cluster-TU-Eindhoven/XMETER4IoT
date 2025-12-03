"""
This file provides various tools to execute a list of experiments.
"""

from concurrent.futures import ALL_COMPLETED, ThreadPoolExecutor, wait

from tqdm import tqdm

from .connect.create_connection import create_connection
from .create_measurement import create_measurement
import os

def execute_experiment(config, measurement_path_prefix, experiment_id):
    success = False
    measurements = []
    while not success:
        # PHASE 1: Initialize all measurements (without device connection)
        measurements = []
        for device in config:
            for measurement_config in device.get("measurements", []):
                # Create measurement without device connection yet
                measurement = create_measurement(
                    measurement_config, 
                    device_id=device["device_id"],
                    experiment_id=experiment_id
                )
                measurements.append(measurement)
        
        # PHASE 2: Create device connections
        for device in config:
            device["connect"] = create_connection(device["connection"], device["device_id"])
            if device.get("program_path", None) is not None:
                if not device["connection"]["type"].lower() in ["ssh"]:
                    raise ValueError(f"Connection type {device['connection']['type']} does not support program_path.")
                # Copy program to device
                device["connect"].copy_to("program", device["program_path"], True, is_dir=True)
                # Update run command to use the copied program path
                device["run_command"] = device["run_command"].replace("{program_path}", "program/" + os.path.basename(device["program_path"]))

        # Assign device connections and run_commands to measurements
        for device in config:
            for measurement in measurements:
                if measurement.get_device_id() == device["device_id"]:
                    # Give measurement access to device connection
                    measurement.set_device(device["connect"], device["run_command"])

        # PHASE 3: Load inputs
        for device in config:
            # We are loading the inputs sequentially. It could be parallelized by
            # loading multiple devices (but one input per device) at the same time.
            # However, the complexity does not seem worth it at this point.
            for input in device.get("inputs", []):
                # Load input data to the device
                device["connect"].copy_to(input["name"], input["value"], input["file"])

        # PHASE 4: Prepare all measurements
        for measurement in measurements:
            measurement.prepare()
            
        # PHASE 5: Run experiment
        with ThreadPoolExecutor() as executor:
            futures = []
            for device in config:
                # Run the experiment command on the device
                futures.append(executor.submit(device["connect"].run, device.get("run_command", "")))
                # TODO: Any output printed by the device is ignored. It can be useful
                # for debugging to write this to a file.

            # Run all measurements in parallel
            for measurement in measurements:
                # Run the measurement during the experiment
                futures.append(executor.submit(measurement.during_run))
            wait(futures, return_when=ALL_COMPLETED) # Wait for all devices to complete their execution

            # Check for exceptions in futures
            for future in futures:
                if future.exception() is not None:
                    raise future.exception()

        # PHASE 6: Finalize measurements
        for measurement in measurements:
            measurement.after_run()

        # PHASE 7: Retrieve measurements
        success = True # Assume success unless a measurement fails
        for measurement in measurements:
            device_id = measurement.get_device_id()
            path = measurement_path_prefix + "/dev_" + str(device_id)
            os.makedirs(path, exist_ok=True)
            measurement_success = measurement.get_measurement(path)
            if not measurement_success:
                # If any measurement fails, we will re-run the experiment
                # to ensure all measurements are successful.
                measurement_name = measurement._config["name"]
                tqdm.write(f"Measurement '{measurement_name}' failed for device {device_id}. Restarting experiment...")
                success = False
                break

        # PHASE 8: Cleanup inputs and measurements on devices
        for device in config:
            for input in device["inputs"]:
                # Cleanup input data from the device
                device["connect"].cleanup(input["name"])
            for measurement in device["measurements"]:
                # Cleanup measurement data from the device
                device["connect"].cleanup(measurement["name"])
            if device.get("program_path", None) is not None:
                device["connect"].cleanup("program")
    
    # Obtain experiment output
    output = []
    for device in config:
        # Collect outputs from the device
        output.append(
            {
                "connection": device["connection"],
                "run_command": device["run_command"],
                "inputs": device["inputs"],
                "measurements": collect_measurements(measurements, device, measurement_path_prefix)
            }
        )

    return output

def collect_measurements(measurements, device, output_path):
    """
    Collects the measurement outputs from the device.
    :param measurements: The list of measurements to collect.
    :param device: The device from which to collect the measurements.
    :param output_path: The path to the directory where the measurement outputs are stored.
    :return: A list of collected measurement outputs.
    """
    output = []
    for measurement in measurements:
        if measurement.get_device_id() == device["device_id"]:
            # Get the measurement output from the device
            device_id = measurement.get_device_id()
            path = output_path + "/dev_" + str(device_id)
            os.makedirs(path, exist_ok=True)
            output.append(measurement.get_clean_output(path))

    return output