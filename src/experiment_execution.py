"""
This file provides various tools to execute a list of experiments.
"""

from concurrent.futures import ThreadPoolExecutor

def execute_experiment(config, measurement_path_prefix):
    success = False
    while not success:
        # Load inputs
        for device in config:
            # We are loading the inputs sequentially. It could be parallelized by
            # loading multiple devices (but one input per device) at the same time.
            # However, the complexity does not seem worth it at this point.
            for input in config.get("inputs", []):
                # Load input data to the device
                device.copy_to(input.get("type"), input.get("data"), input.get("is_file"))

        # Prepare measurements
        for device in config:
            for hw_measurement in config.get("hw_measurements", []):
                hw_measurement.prepare(device)
            for appl_measurement in config.get("appl_measurements", []):
                appl_measurement.prepare(device)
            
        # Run experiment
        with ThreadPoolExecutor() as executor:
            futures = []
            for device in config:
                # Run the experiment command on the device
                futures.append(executor.submit(device.run, config.get("experiment_command", "")))
                # TODO: Any output printed by the device is ignored. It can be useful
                # for debugging to write this to a file.

                # Possibly run measurements in parallel
                for hw_measurement in config.get("hw_measurements", []):
                    futures.append(executor.submit(hw_measurement.during_run, device))
                for appl_measurement in config.get("appl_measurements", []):
                    futures.append(executor.submit(appl_measurement.during_run, device))
            
            futures.wait() # Wait for all devices to complete their execution

        # Finalize measurements
        for device in config:
            for hw_measurement in config.get("hw_measurements", []):
                hw_measurement.after_run(device)
            for appl_measurement in config.get("appl_measurements", []):
                appl_measurement.after_run(device)

        # Retrieve measurements
        success = True # Assume success unless a measurement fails
        for device in config:
            for hw_measurement in config.get("hw_measurements", []):
                measurement_success = hw_measurement.get_measurement(device, measurement_path_prefix)
                if not measurement_success:
                    # If any hardware measurement fails, we will re-run the experiment
                    # to ensure all measurements are successful.
                    success = False
                    break
            for appl_measurement in config.get("appl_measurements", []):
                measurement_success = appl_measurement.get_measurement(device, measurement_path_prefix)
                if not measurement_success:
                    # If any application measurement fails, we will re-run the experiment
                    # to ensure all measurements are successful.
                    success = False
                    break
    return
