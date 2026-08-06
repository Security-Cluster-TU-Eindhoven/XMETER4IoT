from ...measurement import Measurement


@register_measurement("FIDEM.controller_time")
class MeasureControllerTime(Measurement):
    """
    Retrieves FIDEM timing data from the MUD Controller (SSH device).

    The controller's run_command must be fidem_controller_run.py, which starts Kea,
    waits for N_ROUNDS to complete, and saves the log to /tmp/fidem_controller.log.

    Log format written by DHCP_Controller_ec.cc (lines 870-908):
      Per round:  ">>> Round N"  and  ">>> sigma verify: PASS|FAIL"
      After all rounds: one raw integer (nanoseconds) per line, then "Median: <int>"
    """

    def __init__(self, config, device_id, experiment_id):
        super().__init__(config, device_id, experiment_id)
        self._samples_ns = []
        self._median_ns = None

    def prepare(self):
        return

    def during_run(self):
        return

    def after_run(self):
        return

    def get_measurement(self, output_path):
        try:
            log_data = self._device.copy_from('fidem_controller.log')
            samples = []
            median = None
            for line in log_data.splitlines():
                line = line.strip()
                if not line:
                    continue
                # Sorted ns values are plain integers after all rounds complete
                if line.isdigit():
                    samples.append(int(line))
                elif line.startswith('Median:'):
                    # "Median: 123456789"
                    parts = line.split()
                    if len(parts) >= 2:
                        try:
                            median = int(parts[1])
                        except ValueError:
                            median = float(parts[1])
            self._samples_ns = samples
            self._median_ns = median
            return True
        except Exception as e:
            print(f'Error retrieving FIDEM controller measurement: {e}')
            return False

    def get_clean_output(self, output_path):
        output = self._config.copy()
        output['output'] = {
            'samples_ns':  self._samples_ns,
            'median_ns':   self._median_ns,
            'n_samples':   len(self._samples_ns),
        }
        return output

@register_measurement("FIDEM.esp32_time")
class MeasureESP32Time(Measurement):
    """
    Retrieves FIDEM timing data from the ESP32 via UART.

    !! FIRMWARE MODIFICATION REQUIRED !!
    The stock FIDEM ESP32 firmware (dhcp_custom_option_ec.c) auto-runs on power
    and does not implement the XMETER4IoT UART protocol (IN/OUT/OK/NOK).
    Before this class works, the firmware must be modified to:
      1. Wait for 'RUN\\n' on UART before calling wifi_init_sta().
      2. After dhcp_print_summary() finishes, print 'OK\\n' to signal completion.
      3. When it receives 'OUT timing\\n', respond with the summary block + 'OK\\n'.

    Expected UART output format from dhcp_print_summary()
    (dhcp_custom_option_ec.c lines 97-134):
      ===========================================
      9.123
      8.456
      ...
      ===========================================
      Median: 9.000 ms
    """

    def __init__(self, config, device_id, experiment_id):
        super().__init__(config, device_id, experiment_id)
        self._samples_ms = []
        self._median_ms = None

    def prepare(self):
        return

    def during_run(self):
        return

    def after_run(self):
        return

    def get_measurement(self, output_path):
        try:
            # 'timing' key: device responds to 'OUT timing\n' with summary + 'OK'
            uart_data = self._device.copy_from('timing')
            samples = []
            median = None
            in_block = False
            for line in uart_data.splitlines():
                line = line.strip()
                if line.startswith('==='):
                    in_block = not in_block
                    continue
                if in_block:
                    try:
                        samples.append(float(line))
                    except ValueError:
                        pass
                if line.startswith('Median:'):
                    # "Median: 9.000 ms"
                    parts = line.split()
                    if len(parts) >= 2:
                        try:
                            median = float(parts[1])
                        except ValueError:
                            pass
            self._samples_ms = samples
            self._median_ms = median
            return True
        except Exception as e:
            print(f'Error retrieving FIDEM ESP32 measurement: {e}')
            return False

    def get_clean_output(self, output_path):
        output = self._config.copy()
        output['output'] = {
            'samples_ms': self._samples_ms,
            'median_ms':  self._median_ms,
            'n_samples':  len(self._samples_ms),
        }
        return output
