from connect.ssh import ConnectSSH
from connect.uart import ConnectUART

connection_types = {
    "ssh": ConnectSSH,
    "uart": ConnectUART,
}

def create_connection(config):
    class_name = config.get("type")
    if class_name not in connection_types:
        raise ValueError(f"Connection type '{class_name}' is not supported.")
    
    # Instantiate the correct subclass with the provided config and device
    connection_class = connection_types[class_name](config)
    return connection_class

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
    
    def copy_to(self, data_type, data, is_file):
        """
        Copy data to the connected device.
        :param data_type: The type of data to copy (i.e., variable name).
        :param data: The data to copy to the device.
        :param is_file: Boolean indicating if the data is the path to a file.
        """
        raise NotImplementedError("This method should be implemented by subclasses.")

    def copy_from(self, data_type):
        """
        Copy data from the connected device.
        :param data_type: The type of data to copy (i.e., variable name).
        :return: The data copied from the device.
        """
        raise NotImplementedError("This method should be implemented by subclasses.")