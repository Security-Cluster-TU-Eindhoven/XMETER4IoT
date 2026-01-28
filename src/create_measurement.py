from .modules.generic.powertop import PowerTopMeasurement
from .modules.application.example_app import MeasureTime as example_app_time
from .modules.application.pico import MeasureClient as pico_client, MeasureAP as pico_ap, MeasureServer as pico_server
from .modules.application.epptm import MeasureClient as epptm_client
from .modules.application.epptm import MeasureServer as epptm_server
from .modules.application.daas import MeasureClient as daas_client
from .modules.application.daas import MeasureServer as daas_server
from .modules.generic.ram import RAMMeasurement
from .modules.generic.framework_time import FrameworkTimeMeasurement
from .modules.generic.ppk2 import PPK2Measurement

measurements = {
    "ExampleApp.time_measurement": example_app_time,
    "PICO.client": pico_client,
    "PICO.ap_time": pico_ap,
    "PICO.server_time": pico_server,
    "epptm.client_time": epptm_client,
    "epptm.server_time": epptm_server,
    "daas.client_time": daas_client,
    "daas.server_time": daas_server,

    "powertop": PowerTopMeasurement,
    "ram": RAMMeasurement,
    "framework_time": FrameworkTimeMeasurement,
    "ppk2": PPK2Measurement,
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
