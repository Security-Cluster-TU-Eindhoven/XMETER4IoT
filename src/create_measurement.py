from .modules.generic.powertop import PowerTopMeasurement
from .modules.application.example_app import MeasureTime as example_app_time
from .modules.generic.ram import RAMMeasurement
from .modules.generic.framework_time import FrameworkTimeMeasurement

measurements = {
    "ExampleApp.time_measurement": example_app_time,
    
    "powertop": PowerTopMeasurement,
    "ram": RAMMeasurement,
    "framework_time": FrameworkTimeMeasurement
}

def create_measurement(config, device, run_command):
    class_name = config["name"]
    if class_name not in measurements:
        raise ValueError(f"Measurement '{class_name}' is not supported.")
    
    # Instantiate the correct subclass with the provided config and device
    measurement_class = measurements[class_name](config, device, run_command)
    return measurement_class
