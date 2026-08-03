import os

from ...measurement import Measurement
from ...input.input_function import InputFunction
from ...decorators import register_input_function, register_measurement

@register_input_function("ExampleApp.generate_inputs")
class GenerateMessages(InputFunction):
    """Generates sample message files for testing."""
    
    def __init__(self, input_path):
        super().__init__(input_path)

    def generate(self):
        # Note: normally it would make sense to generate these message dynamically.
        messages = [ 
            'Get off your shirts and wait for further instructions!',
            'How much is the fish?',
            'It\'s nice to be important, but it\'s more important to be nice!',
            'Respect to the man in the ice cream van!',
            'To jump or not to jump, that is the question.'
        ]

        # Write them to file
        if not os.path.exists(self._input_path):
            os.makedirs(self._input_path)

        inputs = []
        for i, message in enumerate(messages):
            filename = os.path.join(self._input_path, f'message_{i}.txt')
            with open(filename, 'a') as f:
                f.write(message + '\n')
            inputs.append(filename)

        return inputs

@register_measurement("ExampleApp.time_measurement")
class MeasureTime(Measurement):
    def __init__(self, config, device_id, experiment_id):
        super().__init__(config, device_id, experiment_id)

    def prepare(self):
        # Enable the measurement of server time by setting a config option.
        self._device.copy_to('time_enable', '1', is_file=False)
        return

    def during_run(self):
        # Nothing to do.
        return

    def after_run(self):
        # Nothing to do, built into the server.
        return

    def get_measurement(self, output_path):
        try:
            # Retrieve the time measurement from the device.
            self._time = self._device.copy_from('time.out')
            # Turn off the time measurement again.
            self._device.copy_to('time.conf', '0', is_file=False)
            return True
        except Exception as e:
            print(f"Error retrieving time measurement: {e}")
            return False

    def get_clean_output(self, output_path):
        """
        Returns the time measurement as a string.
        :return: The time measurement as a string.
        """
        if hasattr(self, '_time'):
            output = self._config.copy()
            output['output'] = self._time.strip()
            return output
        else:
            raise ValueError("Measurement has not been performed yet. Call get_measurement first.")