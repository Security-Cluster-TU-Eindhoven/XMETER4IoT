from .registries import measurements

def create_measurement(config, device_id, experiment_id):
    """
    Create a measurement instance.

    :param config: The measurement configuration.
    :param device_id: The unique identifier of the device.
    :param experiment_id: The unique identifier of the experiment.
    :return: A measurement instance.
    """
    class_name = config["name"]
    if class_name not in measurements:
        raise ValueError(f"Measurement '{class_name}' is not supported.")
    
    # Instantiate the correct subclass with the provided config and device
    measurement_class = measurements[class_name](config, device_id, experiment_id)
    return measurement_class
