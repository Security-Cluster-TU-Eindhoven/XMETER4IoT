from connect.ssh import ConnectSSH
from connect.uart import ConnectUART

connection_types = {
    "ssh": ConnectSSH,
    "uart": ConnectUART,
}

def create_connection(config):
    class_name = config.get("type").lower()
    if class_name not in connection_types:
        raise ValueError(f"Connection type '{class_name}' is not supported.")
    
    # Instantiate the correct subclass with the provided config and device
    connection_class = connection_types[class_name](config)
    return connection_class
