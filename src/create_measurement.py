from .modules.generic.powertop import PowerTopMeasurement
from .modules.application.example_app import MeasureTime as example_app_time
from .modules.application.pico import MeasureClient as pico_client, MeasureAP as pico_ap, MeasureServer as pico_server
from .modules.application.epptm import MeasureTime as epptm_time
from .modules.generic.ram import RAMMeasurement

measurements = {
    "ExampleApp.time_measurement": example_app_time,
    "PICO.client": pico_client,
    "PICO.ap_time": pico_ap,
    "PICO.server_time": pico_server,
    "epptm.time": epptm_time,
    
    "powertop": PowerTopMeasurement,
    "ram": RAMMeasurement
}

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
