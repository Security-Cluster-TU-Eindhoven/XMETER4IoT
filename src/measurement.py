hw_measurements = {

}

appl_measurements = {

}

def create_hw_measurement(config, device):
    class_name = config.get("name")
    if class_name not in hw_measurements:
        raise ValueError(f"Hardware measurement '{class_name}' is not supported.")
    
    # Instantiate the correct subclass with the provided config and device
    measurement_class = hw_measurements[class_name](config, device)
    return measurement_class
    
def create_appl_measurement(config, device):
    class_name = config.get("name")
    if class_name not in appl_measurements:
        raise ValueError(f"Application measurement '{class_name}' is not supported.")
    
    # Instantiate the correct subclass with the provided config and device
    measurement_class = appl_measurements[class_name](config, device)
    return measurement_class


class Measurement:
    def __init__(self, config, device):
        """
        Initializes the measurement with the given configuration and device.
        :param config: The configuration for the measurement.
        :param device: The device Connect on which the measurement is running.
        """
        self._config = config
        self._device = device

    def prepare(self):
        """
        Called before the experiment starts. Should include any setup required
        to ensure that the measurement is performed during the execution.
        """
        raise NotImplementedError("This method should be overridden by subclasses.")
    
    def during_run(self):
        """
        Called in parallel with the experiment execution. Should run the 
        measurement during the experiment. Preferrably, this should be used
        minimally to avoid overhead. Moreover, it should not attempt to
        retrieve the measurement output.
        :warnings: Some Connect implementations may not support parallelism.
        """
        raise NotImplementedError("This method should be overridden by subclasses.")
    
    def after_run(self):
        """
        Called after the experiment has finished. Should be used to store the 
        measurement output. Note that this method should not be used to 
        retrieve measurement output, but rather to ensure the measurement is
        finished and any necessary cleanup is done.
        """
        raise NotImplementedError("This method should be overridden by subclasses.")
    
    def get_measurement(self, output_path):
        """
        Returns the measurement output. This method should be called after the
        experiment has finished and the `after_run` method has been called to
        ensure that the measurement is complete.
        
        If the measurement is big (e.g., a file), it should be stored on the
        filesystem of the test framework and the output of this function should
        be a path to the measurement output.
        :param output_path: The path where the measurement output should be stored.
        :return: True iff the measurement was successful and the output was stored.
        If the measurement failed, the measurement will be retried with the same
        inputs.
        """
        raise NotImplementedError("This method should be overridden by subclasses.")
    
    def get_clean_output(self):
        """
        Returns the value to store in the output file, extracted from the file stored
        by the `get_measurement` method. When the measurement is small (e.g., a number),
        this can simply return the value. When the measurement is big (e.g., a file),
        this should return the path to the file.
        :return: The measurement output to store in the output file.
        """
        raise NotImplementedError("This method should be overridden by subclasses.")