from ..Measurement import Measurement

class PowerTopMeasurement(Measurement):
    def __init__(self, config, device):
        super().__init__(config, device)

        self._duration = self.config.get("duration")  # Duration in seconds

    def prepare(self):
        pass
    
    def during_run(self):
        self._device.run(f"sudo powertop --csv=/tmp/powertop.measurement.out -t {self._duration}")
        pass
    
    def after_run(self):
        # Wait until powertop is no longer running
        self._device.run("while [ \"$(pgrep powertop)\" ]; do sleep 1; done")
        pass
    
    def get_measurement(self, output_path):
        powertop_csv = self._device.copy_from("powertop.measurement")

        # In some cases powertop might not have produced any output, redo the measurement
        if len(powertop_csv.strip()) == 0:
            return False

        with open(f"{output_path}powertop.measurement.out", "w") as f:
            f.write(powertop_csv)

        return True

    def get_clean_output(self, output_path):
        results = self._config.copy()
        results["output_file"] = output_path + "/powertop.measurement.out"
        return results