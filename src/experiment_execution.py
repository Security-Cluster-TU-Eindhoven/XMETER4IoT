"""
This file provides various tools to execute a list of experiments.
"""

from concurrent.futures import ThreadPoolExecutor

from connect.create_connection import create_connection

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
                device.get("connect").copy_to(input.get("type"), input.get("data"), input.get("is_file"))
        
        measurements = []
        for device in config:
            for measurement in config.get("measurements", []):
                # Create hardware measurement instance
                measurements.append(measurement.create_measurement(config, device.get("connect")))

        # Prepare measurements
        for measurement in measurements:
            measurement.prepare()
            
        # Run experiment
        with ThreadPoolExecutor() as executor:
            futures = []
            for device in config:
                # Run the experiment command on the device
                futures.append(executor.submit(device.get("connect").run, config.get("experiment_command", "")))
                # TODO: Any output printed by the device is ignored. It can be useful
                # for debugging to write this to a file.

                # Possibly run measurements in parallel
                for measurement in measurements:
                    # Run the measurement during the experiment
                    futures.append(executor.submit(measurement.during_run))

            futures.wait() # Wait for all devices to complete their execution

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
    
    # Obtain experiment output
    output = []
    for device in config:
        # Collect outputs from the device
        output.append(
            {
                "connection": device.get("connection"),
                "run_command": device.get("run_command"),
                "inputs": device.get("inputs"),
                "measurements": collect_measurements(measurements, device)
            }
        )

    return output

def collect_measurements(measurements, device):
    """
    Collects the measurement outputs from the device.
    :param measurements: The list of measurements to collect.
    :param device: The device from which to collect the measurements.
    :return: A list of collected measurement outputs.
    """
    output = []
    for measurement in measurements:
        # NOTE: This check breaks if we have 2 devices with the same
        # configuration. This would mean it's the same device, running multiple
        # applications.
        if measurement.get_device() == device: 
            # Get the measurement output from the device
            output.append(measurement.get_measurement(device))

    return output