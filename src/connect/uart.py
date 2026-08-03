from .connect import Connect
from ..decorators import register_connection
from serial import Serial
import time

@register_connection("uart")
class ConnectUART(Connect):
    def __init__(self, config, device_id):
        super().__init__(device_id)
        if config['type'].lower() != 'uart':
            raise ValueError("Invalid connection type. This class can only initialise UART.")
        self.path = config['path']
        self.baudrate = config['baudrate']
        self.input_command = config['input_command']
        self.output_command = config['output_command']
        self.accept_command = config['accept_command']
        self.cancel_command = config['cancel_command']
        self.clear_command = config.get('clear_command', None)

    def run(self, command):
        self._connect()
        self.connection.write((command + '\n').encode('utf-8'))
        self._wait_for_response([self.accept_command, self.cancel_command], timeout=120)
        self._disconnect()

    def copy_to(self, data_key, data, is_file):
        self._connect()
        raw_data = ""
        if is_file:
            with open(data, 'r') as file:
                raw_data = file.read()
        else:
            raw_data = data
        command = f"{self.input_command} {data_key} {raw_data}"
        self.connection.write((command + '\n').encode('utf-8'))
        response = self._wait_for_response([self.accept_command, self.cancel_command], timeout=10)
        self._disconnect()
        if self.cancel_command in response:
            raise Exception("Failed to copy data: Cancelled by device.")
        
    def copy_from(self, data_key):
        self._connect()
        command = f"{self.output_command} {data_key}"
        self.connection.write((command + '\n').encode('utf-8'))
        response = self._wait_for_response([self.accept_command, self.cancel_command], timeout=10)
        self._disconnect()

        # Take all data before the accept or cancel command
        for end_marker in [self.accept_command, self.cancel_command]:
            idx = response.find(end_marker)
            if idx != -1:
                return response[:idx]
        return response

    def cleanup(self, data_key):
        if self.clear_command is None:
            return
        self._connect()
        command = f'{self.clear_command} {data_key}\n'
        self.connection.write(command.encode('utf-8'))
        self._disconnect()

    def _connect(self):
        try:
            self.connection = Serial(self.path, self.baudrate, timeout=5)
            time.sleep(0.1)  # Wait for serial port to stabilize
            # Flush any leftover data in the buffer
            if self.connection.in_waiting > 0:
                self.connection.read(self.connection.in_waiting)
        except Exception as e:
            print(f"Failed to connect to {self.path}: {e}")

    def _disconnect(self):
        self.connection.close()
        self.connection = None

    def _wait_for_response(self, possible_responses, timeout=10):
        """
        Wait for a specific response from the device.
        """
        data = ""
        start_time = time.time()
        
        while True:
            if time.time() - start_time > timeout:
                print(data)
                raise TimeoutError(f"No response after {timeout}s. Received so far: \n{data}")
            
            if self.connection.in_waiting > 0:
                response = self.connection.read(self.connection.in_waiting).decode('utf-8')
                data += response
                for possible_response in possible_responses:
                    if possible_response in data:  # Check accumulated data, not just new response
                        return data
            else:
                time.sleep(0.01) # Sleep 10ms to reduce busy waiting
                continue