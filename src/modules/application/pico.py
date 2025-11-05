from ...measurement import Measurement

class MeasureClient(Measurement):
    def __init__(self, config, device_id, experiment_id):
        super().__init__(config, device_id, experiment_id)

    def prepare(self):
        # Measurements are taken automatically.
        return

    def during_run(self):
        # Nothing to do.
        return

    def after_run(self):
        # Nothing to do, built into the server.
        return

    def get_measurement(self, output_path):
        try:
            # Retrieve the PICO measurement from the device.
            self._data_risk = self._device.copy_from('risk')
            self._data_layer = self._device.copy_from('layer')
            self._data_immediate = self._device.copy_from('imm')
            self._time_setup = self._device.copy_from('setup')
            return True
        except Exception as e:
            print(f"Error retrieving PICO measurement: {e}")
            return False

    def get_clean_output(self, output_path):
        """
        Returns the PICO measurement as a string.
        :return: The PICO measurement as a string.
        """
        if not (hasattr(self, '_data_risk') and hasattr(self, '_data_layer') and hasattr(self, '_data_immediate')):
            return self._config.copy()
        
        imm_attribute_values = []
        parts = self._data_immediate.split('|')[1:]  # Skip the initial part
        for part in parts:
            key, value = part.split(',')
            imm_attribute_values.append({"key": key, "value": int(value)})

        risk_attribute_values = []
        parts = self._data_risk.split('|')[1:]  # Skip the initial part
        for part in parts:
            key, value = part.split(',')
            risk_attribute_values.append({"key": key, "value": int(value)})

        layer_attribute_values = []
        parts = self._data_layer.split('|')[1:]  # Skip the initial part
        for part in parts:
            key, value = part.split(',')
            layer_attribute_values.append({"key": key, "value": int(value)})

        client_data = {
            "setup_time_ticks":             self._time_setup.strip(),
            "ticks_per_second_zoul":        128,
            "immediate": {
                "exec_time_ticks":          self._data_immediate.split(';t:')[1].split(';')[0].strip(),
                "nr_tokens_sent":           self._data_immediate.split(';d:')[1].split(';')[0].strip(),
                "nr_judgements_received":   self._data_immediate.split(';i:')[1].split(';')[0].strip(),
                "final_decision":           "deny" if self._data_immediate.split(';j:')[1].strip() == 0 else "permit",
                "greatest_disclosure_risk": self._data_immediate.split(';r:')[1].split(';')[0].strip(),
                "attribute_values":         imm_attribute_values
            },
            "risk": {
                "exec_time_ticks":          self._data_risk.split(';t:')[1].split(';')[0].strip(),
                "nr_tokens_sent":           self._data_risk.split(';d:')[1].split(';')[0].strip(),
                "nr_judgements_received":   self._data_risk.split(';i:')[1].split(';')[0].strip(),
                "final_decision":           "deny" if self._data_risk.split(';j:')[1].strip() == 0 else "permit",
                "greatest_disclosure_risk": self._data_risk.split(';r:')[1].split(';')[0].strip(),
                "attribute_values":         risk_attribute_values
            },
            "layer": {
                "exec_time_ticks":          self._data_layer.split(';t:')[1].split(';')[0].strip(),
                "nr_tokens_sent":           self._data_layer.split(';d:')[1].split(';')[0].strip(),
                "nr_judgements_received":   self._data_layer.split(';i:')[1].strip(),
                "final_decision":           "deny" if self._data_layer.split(';j:')[1].strip() == 0 else "permit",
                "greatest_disclosure_risk": self._data_layer.split(';r:')[1].strip(),
                "attribute_values":         layer_attribute_values
            }
        }

        output = self._config.copy()
        output['output'] = client_data
        return output
    
class MeasureAP(Measurement):
    def __init__(self, config, device_id, experiment_id):
        super().__init__(config, device_id, experiment_id)
        self._total_time = None

    def prepare(self):
        # Measurements are taken automatically by the AP.
        return

    def during_run(self):
        # Nothing to do.
        return

    def after_run(self):
        # Nothing to do, timing is built into the AP.
        return

    def get_measurement(self, output_path):
        try:
            # Retrieve the timing measurement from the AP device.
            time_data = self._device.copy_from('time.out')
            self._total_time = float(time_data.strip())
            self._device.cleanup('time.out')
            return True
        except Exception as e:
            print(f"Error retrieving AP timing measurement: {e}")
            return False

    def get_clean_output(self, output_path):
        """
        Returns the AP timing measurement.
        :return: Dictionary containing the total request processing time.
        """
        output = self._config.copy()
        if self._total_time is not None:
            output['output'] = {
                "total_request_time_seconds": self._total_time
            }
        return output

class MeasureServer(Measurement):
    def __init__(self, config, device_id, experiment_id):
        super().__init__(config, device_id, experiment_id)
        self._time_by_risk = None
        self._time_by_layer = None
        self._time_immediate = None

    def prepare(self):
        # Measurements are taken automatically by the server.
        return

    def during_run(self):
        # Nothing to do.
        return

    def after_run(self):
        # Nothing to do, timing is built into the server.
        return

    def get_measurement(self, output_path):
        try:
            # Retrieve the timing measurement from the server device.
            time_data = self._device.copy_from('time.out')
            lines = time_data.strip().split('\n')
            
            # We expect exactly 3 entries
            if len(lines) != 3:
                print(f"Error: Expected 3 timing entries, got {len(lines)}")
                return False
            
            # First entry: by_risk, Second: by_layer, Third: immediate
            self._time_by_risk = float(lines[0].strip())
            self._time_by_layer = float(lines[1].strip())
            self._time_immediate = float(lines[2].strip())
            
            self._device.cleanup('time.out')

            return True
        except Exception as e:
            print(f"Error retrieving server timing measurement: {e}")
            return False

    def get_clean_output(self, output_path):
        """
        Returns the server timing measurement.
        :return: Dictionary containing the total request processing time for each strategy.
        """
        output = self._config.copy()
        if self._time_by_risk is not None and self._time_by_layer is not None and self._time_immediate is not None:
            output['output'] = {
                "server_time_by_risk": self._time_by_risk,
                "server_time_by_layer": self._time_by_layer,
                "server_time_immediate": self._time_immediate
            }
        return output