from .ssh import ConnectSSH
from .uart import ConnectUART

connection_types = {
    "ssh": ConnectSSH,
    "uart": ConnectUART,
}

def create_connection(config, device_id):
    class_name = config["type"].lower()
    if class_name not in connection_types:
        raise ValueError(f"Connection type '{class_name}' is not supported.")
    
    # Instantiate the correct subclass with the provided config and device
    connection_class = connection_types[class_name](config, device_id)
    return connection_class
