from ...measurement import Measurement
from ppk2_api.ppk2_api import PPK2_MP

class PPK2Measurement(Measurement):
    def __init__(self, config, device_id, experiment_id):
        super().__init__(config, device_id, experiment_id)

    def prepare(self):
        pass
    
    def during_run(self):
        pass
    
    def after_run(self):
        pass
    
    def get_measurement(self, output_path):
        pass

    def get_clean_output(self, output_path):
        pass