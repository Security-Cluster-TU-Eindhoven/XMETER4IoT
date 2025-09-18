class Connect:
    def __init__(self):
        """
        Initialize the connection object.
        Parameters dependent on the specific connection type.
        """
        raise NotImplementedError("This method should be implemented by subclasses.")

    def run(self, command):
        """
        Run a command on the connected device.
        """
        raise NotImplementedError("This method should be implemented by subclasses.")
    
    def copy_to(self, data_key, data, is_file):
        """
        Copy data to the connected device.
        :param data_key: The type of data to copy (i.e., variable name).
        :param data: The data to copy to the device.
        :param is_file: Boolean indicating if the data is the path to a file.
        """
        raise NotImplementedError("This method should be implemented by subclasses.")

    def copy_from(self, data_key):
        """
        Copy data from the connected device.
        :param data_key: The type of data to copy (i.e., variable name).
        :return: The data copied from the device.
        """
        raise NotImplementedError("This method should be implemented by subclasses.")
    
    def cleanup(self, data_key):
        """
        Cleanup a given data type on the connected device.
        :param data_key: The type of data to clean up (i.e., variable name).
        """
        raise NotImplementedError("This method should be implemented by subclasses.")