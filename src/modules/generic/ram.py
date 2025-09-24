from time import time
import shlex

from ...measurement import Measurement

class RAMMeasurement(Measurement):
    def __init__(self, config, device, run_command):
        super().__init__(config, device, run_command)

        self._frequency = config.get("frequency", 0) # Frequency <= 0 means one shot

    def prepare(self):
        pass
    
    def during_run(self):
        time.sleep(1) # Wait a bit to ensure the command is running
        if self._frequency <= 0:
            # One shot measurement
            self._measurement_command = f"cat /proc/$(pgrep {shlex.quote(self._run_command)})/statm > /tmp/ram.log"
        else:
            # Continuous measurement until killed
            self._measurement_command = f"while true; do cat /proc/$(pgrep {shlex.quote(self._run_command)})/statm >> /tmp/ram.measurement.out; sleep {self._frequency}; done"

        self._device.run(self._measurement_command)
    
    def after_run(self):
        self._device.run(f"killall -9 '{shlex.quote(self._measurement_command)}'")
        pass
    
    def get_measurement(self, output_path):
        raw_measurement = self._device.copy_from("ram.measurement")
        with open(f"{output_path}/ram.measurement.out", "w") as f:
            f.write(raw_measurement)
        return True

    def get_clean_output(self, output_path):
        results = self._config.copy()
        with open(f"{output_path}/ram.measurement.out", "r") as f:
            lines = f.readlines()
        
        if self._frequency <= 0:
            results["pages"] = int(lines[0].strip().split()[0])
        else:
            results["max_pages"] = max([line[0].strip() for line in lines])
            results["avg_pages"] = sum([line[0].strip() for line in lines]) / len(lines)
            results["min_pages"] = min([line[0].strip() for line in lines])

        return results

