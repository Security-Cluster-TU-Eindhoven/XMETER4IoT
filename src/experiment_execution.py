"""
This file provides various tools to execute a list of experiments.
"""

from concurrent.futures import ThreadPoolExecutor

def execute_experiment(config, measurement_path_prefix):
    success = False
    measurements = []
    while not success:
        # Load inputs
        for device in config:
            # We are loading the inputs sequentially. It could be parallelized by
            # loading multiple devices (but one input per device) at the same time.
            # However, the complexity does not seem worth it at this point.
            for input in config.get("inputs", []):
                # Load input data to the device
                device.copy_to(input.get("type"), input.get("data"), input.get("is_file"))
        
        measurements = []
        for device in config:
            for hw_measurement in config.get("hw_measurements", []):
                # Create hardware measurement instance
                measurements.append(hw_measurement.create_hw_measurement(config, device))
            for appl_measurement in config.get("appl_measurements", []):
                # Create application measurement instance
                measurements.append(appl_measurement.create_appl_measurement(config, device))

        # Prepare measurements
        for measurement in measurements:
            measurement.prepare()
            
        # Run experiment
        with ThreadPoolExecutor() as executor:
            futures = []
            for device in config:
                # Run the experiment command on the device
                futures.append(executor.submit(device.run, config.get("experiment_command", "")))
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
    return
