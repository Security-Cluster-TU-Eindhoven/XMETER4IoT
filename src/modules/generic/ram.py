from time import time
import shlex

from ...measurement import Measurement
from ...decorators import register_measurement

@register_measurement("ram")
class RAMMeasurement(Measurement):
    def __init__(self, config, device_id, experiment_id):
        super().__init__(config, device_id, experiment_id)

        self._frequency = config.get("frequency", 0) # Frequency <= 0 means one shot

    def prepare(self):
        self._device.cleanup("stop_ram")
        pass
    
    def during_run(self):
        if self._frequency <= 0:
            # One shot measurement
            self._measurement_command = f"cat /proc/$(pgrep {shlex.quote(self._run_command)})/statm > /tmp/ram.log"
        else:
            # Continuous measurement until killed
            self._measurement_command = f"while [ ! -f /tmp/stop_ram ]; do cat /proc/$(pgrep {shlex.quote(self._run_command.split()[0])})/statm >> /tmp/ram.measurement.out; sleep {self._frequency}; done"
        self._device.run(self._measurement_command)
    
    def after_run(self):
        self._device.run(f"touch /tmp/stop_ram")
        pass
    
    def get_measurement(self, output_path):
        raw_measurement = self._device.copy_from("ram.measurement.out")
        with open(f"{output_path}/ram.measurement.out", "w") as f:
            f.write(raw_measurement)
        self._device.cleanup("ram.measurement.out")
        return True

    def get_clean_output(self, output_path):
        results = self._config.copy()
        with open(f"{output_path}/ram.measurement.out", "r") as f:
            lines = f.readlines()
        
        if self._frequency <= 0:
            results["pages"] = int(lines[0].strip().split()[0])
        else:
            vals = [int(line.split()[0].strip()) for line in lines if not line == "0 0 0 0 0 0 0"]
            if not len(vals) == 0:
                results["max_pages"] = max(vals)
                results["avg_pages"] = sum(vals) / len(vals)
                results["min_pages"] = min(vals)
        return results

