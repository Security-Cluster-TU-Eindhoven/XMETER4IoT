from measurement import Measurement


def generate_messages(input_path):
    # Note: normally it would make sense to generate these message dynamically.
    messages = [ 
        'Get off your shirts and wait for further instructions!',
        'How much is the fish?',
        'It\'s nice to be important, but it\'s more important to be nice!',
        'Respect to the man in the ice cream van!',
        'To jump or not to jump, that is the question.'
        ]

    # Write them to file
    import os

    if not os.path.exists(input_path):
        os.makedirs(input_path)

    inputs = []
    for i, message in enumerate(messages):
        filename = os.path.join(input_path, f'message_{i}.txt')
        with open(filename, 'a') as f:
            f.write(message + '\n')
        inputs.append(filename)

    return inputs

class MeasureTime(Measurement):
    def prepare(self, device):
        # Enable the measurement of server time by setting a config option.
        device.copy_to('time_enable', '1', is_file=False)
        return

    def during_run(self, device):
        # Nothing to do.
        return

    def after_run(self, device):
        # Nothing to do, built into the server.
        return

    def get_measurement(self, device):
        # Retrieve the time measurement from the device.
        time = device.copy_from('time')
        # Turn off the time measurement again.
        device.copy_to('time.conf', '0', is_file=False)
        return time