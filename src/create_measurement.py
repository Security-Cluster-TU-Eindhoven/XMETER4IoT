from .modules.generic.powertop import PowerTopMeasurement
from .modules.application.example_app import MeasureTime as example_app_time
from .modules.application.epptm import MeasureClient as epptm_client
from .modules.application.epptm import MeasureServer as epptm_server
from .modules.generic.ram import RAMMeasurement
from .modules.generic.framework_time import FrameworkTimeMeasurement

measurements = {
    "ExampleApp.time_measurement": example_app_time,
    "epptm.client": epptm_client,
    "epptm.server": epptm_server,
    "powertop": PowerTopMeasurement,
    "ram": RAMMeasurement,
    "framework_time": FrameworkTimeMeasurement
}

def create_measurement(config, device_id, experiment_id):
    class_name = config["name"]
    if class_name not in measurements:
        raise ValueError(f"Measurement '{class_name}' is not supported.")
    
    # Instantiate the correct subclass with the provided config and device
    measurement_class = measurements[class_name](config, device_id, experiment_id)
    return measurement_class
