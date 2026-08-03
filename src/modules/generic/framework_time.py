from time import time

from ...measurement import Measurement
from ...decorators import register_measurement

@register_measurement("framework_time")
class FrameworkTimeMeasurement(Measurement):
    def __init__(self, config, device_id, experiment_id):
        super().__init__(config, device_id, experiment_id)

    def prepare(self):
        pass
    
    def during_run(self):
        # Start time is recorded at the same time the run_command thread is started
        self._start_time = time()
    
    def after_run(self):
        # End time is recorded after all threads have finished.
        # after_run() is called in a loop, so there may be some overhead if this is at the end of the loop.
        self._end_time = time()
    
    def get_measurement(self, output_path):
        with open(f"{output_path}/framework_time.out", "w") as f:
            f.write(str(self._end_time - self._start_time))
        return self._end_time > self._start_time

    def get_clean_output(self, output_path):
        results = self._config.copy()
        results["framework_time"] = self._end_time - self._start_time
        return results
