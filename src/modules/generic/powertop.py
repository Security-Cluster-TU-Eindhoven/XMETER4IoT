import csv

from ...measurement import Measurement

class PowerTopMeasurement(Measurement):
    def __init__(self, config, device_id, experiment_id):
        super().__init__(config, device_id, experiment_id)

        if "duration_path" in self._config:
            # Read duration from path
            offset = self._config.get("duration", 0.0)
            file = self._config["duration_path"] + f"/{self._experiment_id}/dev_{self._device_id}/framework_time.out"
            with open(file, "r") as f:
                self._duration = float(f.read().strip()) + offset
        else:
            self._duration = self._config["duration"]  # Duration in seconds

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
        powertop_csv = self._device.copy_from("powertop.measurement.out")

        # In some cases powertop might not have produced any output, redo the measurement
        if len(powertop_csv.strip()) == 0:
            print("Empty powertop file")
            return False

        # Save the CSV output to file
        with open(f"{output_path}/powertop.measurement.csv", "w") as f:
            print("####################################")
            print(powertop_csv)
            print("####################################")
            f.write(powertop_csv)

        return True

    def get_clean_output(self, output_path):
        results = self._config.copy()
        results["csv_file"] = output_path + "/powertop.measurement.csv"
        results["power_watts"] = self._parse_csv_power(results["csv_file"])
        return results

    def _parse_csv_power(self, csv_file):
        total_watts = 0.0

        with open(csv_file, "r") as f:
            reader = csv.reader(f, delimiter=';')
            rows = list(reader)

        # Identify the section with software power consumption
        begin = rows.index([' *  *  *   Overview of Software Power Consumers   *  *  *'])
        end = rows.index([' *  *  *   Device Power Report   *  *  *'])
        power_data = rows[begin + 3:end - 4]

        for row in power_data:
            if len(row) < 8:
                continue
            if self._run_command in row[6]:  # Check for our process
                value, unit = row[7].split()
                value = float(value)
                if unit == "mW":
                    value *= 0.001
                elif unit == "uW":
                    value *= 0.000001
                # If unit is W, keep as is
                total_watts += value

        return total_watts
