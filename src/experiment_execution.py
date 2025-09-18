"""
This file provides various tools to execute a list of experiments.
"""

from concurrent.futures import ALL_COMPLETED, ThreadPoolExecutor, wait

from connect.create_connection import create_connection
from create_measurement import create_measurement

def execute_experiment(config, measurement_path_prefix):
    success = False
    measurements = []
    while not success:
        # Configure devices
        for device in config:
            device["connect"] = create_connection(device.get("connection"))

        # Load inputs
        for device in config:
            # We are loading the inputs sequentially. It could be parallelized by
            # loading multiple devices (but one input per device) at the same time.
            # However, the complexity does not seem worth it at this point.
            for input in device.get("inputs", []):
                # Load input data to the device
                device.get("connect").copy_to(input.get("name"), input.get("value"), input.get("is_file"))
        
        measurements = []
        for device in config:
            for measurement in device.get("measurements"):
                # Create hardware measurement instance
                measurements.append(create_measurement(measurement, device.get("connect"), device.get("run_command")))

        # Prepare measurements
        for measurement in measurements:
            measurement.prepare()
            
        # Run experiment
        with ThreadPoolExecutor() as executor:
            futures = []
            for device in config:
                # Run the experiment command on the device
                futures.append(executor.submit(device.get("connect").run, device.get("run_command", "")))
                # TODO: Any output printed by the device is ignored. It can be useful
                # for debugging to write this to a file.

                # Possibly run measurements in parallel
                for measurement in measurements:
                    # Run the measurement during the experiment
                    futures.append(executor.submit(measurement.during_run))
            wait(futures, return_when=ALL_COMPLETED) # Wait for all devices to complete their execution

        # Finalize measurements
        for measurement in measurements:
            measurement.after_run()

        # Retrieve measurements
        success = True # Assume success unless a measurement fails
        for measurement in measurements:
            # Get the measurement output from the device
            measurement_success = measurement.get_measurement(measurement_path_prefix)
            if not measurement_success:
                # If any measurement fails, we will re-run the experiment
                # to ensure all measurements are successful.
                success = False
                break

        # Cleanup inputs and measurements on devices
        for device in config:
            for input in device["inputs"]:
                # Cleanup input data from the device
                device["connect"].cleanup(input["name"])
            for measurement in device["measurements"]:
                # Cleanup measurement data from the device
                device["connect"].cleanup(measurement.get_measurement_name())
    
    # Obtain experiment output
    output = []
    for device in config:
        # Collect outputs from the device
        output.append(
            {
                "connection": device.get("connection"),
                "run_command": device.get("run_command"),
                "inputs": device.get("inputs"),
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
        # NOTE: This check breaks if we have 2 devices with the same
        # configuration. This would mean it's the same device, running multiple
        # applications: shouldn't be a problem.
        if measurement.get_device() == device.get("connect"):
            # Get the measurement output from the device
            output.append(measurement.get_clean_output(output_path))

    return output