from ...measurement import Measurement
from ppk2_api.ppk2_api import PPK2_MP, PPK2_Command
import threading
import time
from ...decorators import register_measurement
import struct
import tempfile
import os
import csv

# Binary record format: double uA, double power_nW, int32 logic_state
_RECORD_FORMAT = 'ddi'
_RECORD_SIZE = struct.calcsize(_RECORD_FORMAT)

@register_measurement("ppk2")
class PPK2Measurement(Measurement):
    def __init__(self, config, device_id, experiment_id):
        super().__init__(config, device_id, experiment_id)

        self._serial_port = config['serial_port']
        self._src_mvolt = int(config.get('source_voltage', 3.3) * 1000)
        self._use_logic_port = config.get('use_logic_port', False)
        
        # Initialize PPK2 hardware and power on device IMMEDIATELY
        # This must happen before device connection is attempted

        # Try to reset the serial port if it was previously opened
        try:
            import serial
            temp_ser = serial.Serial(self._serial_port, timeout=0.1)
            temp_ser.close()
            time.sleep(0.5)
        except:
            pass  # Port wasn't open, which is fine
        
        # Create PPK2 instance
        self._ppk2 = PPK2_MP(self._serial_port)
        time.sleep(1.0)
        
        # Aggressively drain serial buffer to prevent UTF-8 decode errors.
        try:
            self._ppk2.ser.reset_input_buffer()
            self._ppk2.ser.reset_output_buffer()
            time.sleep(0.3)
            
            # Read until buffer is empty
            original_timeout = self._ppk2.ser.timeout
            self._ppk2.ser.timeout = 0.05
            for _ in range(20):
                if not self._ppk2.ser.read(10000):
                    break
                time.sleep(0.05)
            self._ppk2.ser.timeout = original_timeout
        except Exception as e:
            print(f"Warning: Could not drain serial buffer: {e}")
        
        # Configure PPK2
        self._ppk2.get_modifiers()
        self._ppk2.use_source_meter()
        self._ppk2.set_source_voltage(self._src_mvolt)
        self._ppk2.toggle_DUT_power("ON")
        time.sleep(0.5)
        
        # Buffer management
        self._temp_file_path = None
        self._temp_file = None
        self._sample_count = 0
        self._file_lock = threading.Lock()
        self._stop_buffer_thread = threading.Event()
        self._buffer_thread = None
    
    def __del__(self):
        """Destructor to ensure PPK2 is properly cleaned up."""
        self._cleanup_ppk2()
        self._cleanup_temp_file()

    def _cleanup_temp_file(self):
        """Close and remove the temporary binary measurement file."""
        with self._file_lock:
            if self._temp_file is not None:
                try:
                    self._temp_file.close()
                except Exception:
                    pass
                self._temp_file = None
        if self._temp_file_path is not None:
            try:
                os.remove(self._temp_file_path)
            except Exception:
                pass
            self._temp_file_path = None

    def _cleanup_ppk2(self):
        """Clean up PPK2 device by powering off, resetting, and closing."""
        if not hasattr(self, '_ppk2') or self._ppk2 is None:
            return
            
        try:
            self._ppk2.toggle_DUT_power("OFF")
            # Flush buffer to prevent unicode errors on next init
            for _ in range(5):
                self._ppk2.get_data()
                time.sleep(0.1)
            # Send RESET command
            self._ppk2._write_serial((PPK2_Command.RESET,))
            time.sleep(0.5)
            self._ppk2.ser.close()
        except:
            pass

    def prepare(self):
        # PPK2 is already initialized and powered on in __init__()
        pass
    
    def during_run(self):
        # Reset per-run state and create a fresh temporary binary file
        self._sample_count = 0
        fd, self._temp_file_path = tempfile.mkstemp(suffix='.bin', prefix='ppk2_')
        self._temp_file = os.fdopen(fd, 'wb')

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
        self._process_ppk2_data(self._ppk2.get_data())

        # Stop measuring and flush the temp file to disk
        self._ppk2.stop_measuring()
        with self._file_lock:
            if self._temp_file is not None:
                self._temp_file.flush()
                os.fsync(self._temp_file.fileno())
    
    def _process_ppk2_data(self, read_data):
        """Process raw PPK2 data and write immediately to the binary temp file."""
        if read_data is None or read_data == b'':
            return
            
        try:
            uA_samples, raw_digital = self._ppk2.get_samples(read_data)
            if uA_samples is not None and len(uA_samples) > 0:
                buf = bytearray()
                for i in range(len(uA_samples)):
                    logic_state = raw_digital[i] if raw_digital is not None and i < len(raw_digital) else 0
                    power_nW = uA_samples[i] * self._src_mvolt
                    buf += struct.pack(_RECORD_FORMAT, uA_samples[i], power_nW, logic_state)
                with self._file_lock:
                    if self._temp_file is not None:
                        self._temp_file.write(buf)
                        self._temp_file.flush()
                        self._sample_count += len(uA_samples)
        except Exception as e:
            print(f"Warning: Error processing PPK2 data: {e}")
    
    def get_measurement(self, output_path):
        # Process and save the measurement data
        # Measurement is in uA, retrieved at 100kHz
        if self._sample_count == 0:
            print("Warning: No measurement data collected.")
            return False

        # Close the temp file before reading
        with self._file_lock:
            if self._temp_file is not None:
                self._temp_file.close()
                self._temp_file = None

        # Convert the binary temp file to CSV row-by-row, then delete it
        try:
            with open(self._temp_file_path, 'rb') as binfile, \
                 open(f"{output_path}/ppk2.measurement.csv", "w", newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(["Current uA", "Power nW", "Logic port"])
                while True:
                    raw = binfile.read(_RECORD_SIZE)
                    if len(raw) < _RECORD_SIZE:
                        break
                    uA, nW, logic_state = struct.unpack(_RECORD_FORMAT, raw)
                    writer.writerow([uA, nW, logic_state])
        finally:
            # Always remove the temp binary file to free space for subsequent iterations
            self._cleanup_temp_file()

        return True

    def get_clean_output(self, output_path):
        # Clean up PPK2 device
        self._cleanup_ppk2()

        # Stream through the CSV file to accumulate energy without loading it all into memory
        csv_path = f"{output_path}/ppk2.measurement.csv"
        if not self._use_logic_port:
            energy_nWs = 0.0
            with open(csv_path, 'r', newline='') as csvfile:
                reader = csv.reader(csvfile)
                next(reader)  # skip header
                for row in reader:
                    energy_nWs += float(row[1]) / 1e5
            energy_joules = energy_nWs / 1e9
        else:
            energy_by_logic_state = {}
            with open(csv_path, 'r', newline='') as csvfile:
                reader = csv.reader(csvfile)
                next(reader)  # skip header
                for row in reader:
                    nW = float(row[1])
                    logic_state = int(row[2])
                    energy_by_logic_state[logic_state] = energy_by_logic_state.get(logic_state, 0.0) + nW/1e5
            energy_joules_by_state = {state: nWs / 1e9 for state, nWs in energy_by_logic_state.items()}

        # Build the output dictionary with energy measurements
        results = {}
        results["csv_file"] = csv_path
        
        if not self._use_logic_port:
            results["energy_joules"] = energy_joules
        else:
            total_energy = sum(energy_joules_by_state.values())
            results["energy_joules_total"] = total_energy
            for state, energy in energy_joules_by_state.items():
                if energy > total_energy * 0.001:  # At least 0.1% of total
                    results[f"energy_joules_{state}"] = energy
            
        # Return config with output field
        output = self._config.copy()
        output['output'] = results
        return output
    
    def _buffer_drain_loop(self):
        """Background thread that periodically retrieves data from PPK2 buffer to prevent overflow."""
        while not self._stop_buffer_thread.is_set():
            try:
                self._process_ppk2_data(self._ppk2.get_data())
            except Exception as e:
                print(f"Warning: Error reading PPK2 buffer: {e}")
            time.sleep(0.2)
