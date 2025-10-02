class Measurement:
    def __init__(self, config, device_id, experiment_id):
        """
        Initializes the measurement with the given configuration.
        :param config: The configuration for the measurement.
        :param device_id: The unique identifier for the device.
        :param run_command: The command that will be run on the device during the experiment (can be None initially).
        :param experiment_id: The unique identifier for the experiment.
        :note: device and run_command may be None during __init__. They will be set via set_device() before prepare() is called.
        :note: Measurements that need to power hardware (e.g., PPK2) should do so in __init__() before device connection is established.
        """
        self._config = config
        self._experiment_id = experiment_id
        self._device_id = device_id
        self._device = None
        self._run_command = None

        # Check that config dictionary does not contain the "output" field, as
        # this is reserved for the measurement output.
        if "output" in self._config:
            raise ValueError("The 'output' field is reserved for the measurement " \
            "output and should not be present in the config dictionary.")

    def set_device(self, device, run_command):
        """
        Sets the device connection and run command for this measurement.
        Called after the device connection is established but before prepare() is called.
        :param device: The device Connect object.
        :param run_command: The command that will be run on the device.
        """
        self._device = device
        self._run_command = run_command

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
        :param output_path: The path to the directory where the measurement output 
        should be stored.
        :return: True iff the measurement was successful and the output was stored.
        If the measurement failed, the measurement will be retried with the same
        inputs.
        """
        raise NotImplementedError("This method should be overridden by subclasses.")
    
    def get_clean_output(self, output_path):
        """
        Returns the value to store in the output file, extracted from the file stored
        by the `get_measurement` method. When the measurement is small (e.g., a number),
        this can simply return the value. When the measurement is big (e.g., a file),
        this should return the path to the file.
        :param output_path: The path to the directory where the measurement output 
        was previously stored.
        :return: The measurement output formatted as the _config dictionary, with added
        field "output".
        """
        raise NotImplementedError("This method should be overridden by subclasses.")
    
    def get_device_id(self):
        return self._device_id