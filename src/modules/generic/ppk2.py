from ...measurement import Measurement
from ppk2_api.ppk2_api import PPK2_MP
import threading
import time

class PPK2Measurement(Measurement):
    def __init__(self, config, device_id, experiment_id):
        super().__init__(config, device_id, experiment_id)

        self._serial_port = config['serial_port']
        self._src_mvolt = config.get('source_voltage', 3.3) * 1000  # Default to 3.3V if not specified
        self._use_logic_port = config.get('use_logic_port', False)
        
        # Initialize PPK2 hardware and power on device IMMEDIATELY
        # This must happen before device connection is attempted
        self._ppk2 = PPK2_MP(self._serial_port)
        self._ppk2.get_modifiers()
        self._ppk2.use_source_meter()
        self._ppk2.set_source_voltage(self._src_mvolt)
        self._ppk2.toggle_DUT_power("ON")
        
        # Buffer management
        self._measurement_data = []
        self._stop_buffer_thread = threading.Event()
        self._buffer_thread = None

    def prepare(self):
        # PPK2 is already initialized and powered on in __init__()
        pass
    
    def during_run(self):
        # Start measuring and return immediately
        self._ppk2.start_measuring()
        
        # Start background thread to periodically drain the buffer
        self._stop_buffer_thread.clear()
        self._buffer_thread = threading.Thread(target=self._buffer_drain_loop, daemon=True)
        self._buffer_thread.start()
    
    def after_run(self):
        # Stop the buffer drain thread
        self._stop_buffer_thread.set()
        if self._buffer_thread is not None:
            self._buffer_thread.join(timeout=2.0)
        
        # Retrieve any remaining data from the buffer
        try:
            read_data = self._ppk2.get_data()
            if read_data is not None and len(read_data) > 0:
                self._measurement_data.extend(read_data)
        except Exception as e:
            print(f"Warning: Error reading final PPK2 buffer: {e}")
        
        # Stop measuring
        self._ppk2.stop_measuring()
    
    def get_measurement(self, output_path):
        # Process and save the measurement data
        # Measurement is in uA, retrieved at 100kHz
        if not self._measurement_data:
            print("Warning: No measurement data collected.")
            return False
        
        if len(self._measurement_data) == 0:
            print("Warning: Insufficient measurement data collected.")
            return False

        # Save raw measurement data to file
        import csv
        with open(f"{output_path}/ppk2.measurement.csv", "w") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["Current uA", "Power nW", "Logic port"])
            for (uA, uW, logic_state) in self._measurement_data:
                writer.writerow([uA, uW, logic_state])
        
        return True

    def get_clean_output(self, output_path):
        # All measurements should have been retrieved, so disable the DUT
        self._ppk2.toggle_DUT_power("OFF")

        # Combine measurement data
        if not self._use_logic_port:
            energy_nWs = sum(nW/1e5 for (_, nW, _) in self._measurement_data) # Energy in nano Watt-seconds
            energy_joules = energy_nWs / 1e9  # Convert nWs to Joules
        else:
            energy_by_logic_state = []
            for (_, nW, logic_state) in self._measurement_data:
                if logic_state not in energy_by_logic_state:
                    energy_by_logic_state[logic_state] = 0
                energy_by_logic_state[logic_state] += nW/1e5
            energy_joules_by_state = []
            for i in energy_by_logic_state:
                energy_joules_by_state[i] = energy_by_logic_state[i] / 1e9  # Convert nWs to Joules

        # Create results object
        results = self._config.copy()
        results["output_path"] = f"{output_path}/ppk2.measurement.out"
        if not self._use_logic_port:
            results["energy_joules"] = energy_joules
        else:
            total_energy = sum(energy_joules_by_state)
            for i in energy_joules_by_state:
                if total_energy * 0.001 < energy_joules_by_state[i]: # Needs to be at least 0.1% of total energy to be reported
                    results[f"energy_joules_{i}"] = energy_joules_by_state[i]
        return results
    
    def _buffer_drain_loop(self):
        """
        Background thread that periodically retrieves data from PPK2 buffer
        to prevent overflow.
        """
        while not self._stop_buffer_thread.is_set():
            try:
                # Read samples from the buffer (non-blocking)
                (uA, logic_state) = self._ppk2.get_data()
                if uA is not None and logic_state is not None:
                    for i in range(len(uA)):
                        self._measurement_data.append((uA[i], uA[i] * self._src_mvolt, logic_state[i]))
            except Exception as e:
                # Log error but continue draining
                print(f"Warning: Error reading PPK2 buffer: {e}")
            
            # Sleep briefly to avoid busy-waiting
            time.sleep(0.2)