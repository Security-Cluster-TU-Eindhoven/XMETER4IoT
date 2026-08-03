from ...measurement import Measurement
from ...decorators import register_measurement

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

@register_measurement("epptm.server_time")
class MeasureServer(Measurement):
    def prepare(self):
        # Enable the measurement of server time by setting a config option.
        #self._device.copy_to('time_enable', '1', is_file=False)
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
            space_data = self._device.copy_from('benchmarkcollisions_server_exppc_space_DR_trunc_RPI_cov9.txt')
           
            if len(space_data.strip()) == 0:
                return False

            # Save the CSV output to file
            with open(f"{output_path}/server.space.measurement.csv", "w") as f:
                f.write(space_data)

            time_data = self._device.copy_from('benchmarkcollisions_server_exppc_time_DR_trunc_RPI_cov9.txt')
           
            if len(time_data.strip()) == 0:
                return False

            # Save the CSV output to file
            with open(f"{output_path}/server.time.measurement.csv", "w") as f:
                f.write(time_data)

            return True
        except Exception as e:
            print(f"Error retrieving time measurement: {e}")
            return False

    def get_clean_output(self, output_path):
        """
        Returns the time measurement as a string.
        :return: The time measurement as a string.
        """
        results = self._config.copy()
        results["space_csv_file"] = output_path + "/server.space.measurement.csv"
        results["time_csv_file"] = output_path + "/server.time.measurement.csv"
        return results

@register_measurement("epptm.client_time")
class MeasureClient(Measurement):
    def prepare(self):
        # Enable the measurement of server time by setting a config option.
        #self._device.copy_to('time_enable', '1', is_file=False)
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
            space_data = self._device.copy_from('benchmarkcollisions_client_explap_space_MD_full_ramv9.txt')
           
            if len(space_data.strip()) == 0:
                return False

            # Save the CSV output to file
            with open(f"{output_path}/client.space.measurement.csv", "w") as f:
                f.write(space_data)
            
            time_data = self._device.copy_from('benchmarkcollisions_client_explap_time_MD_full_ramv9.txt')
           
            if len(time_data.strip()) == 0:
                return False

            # Save the CSV output to file
            with open(f"{output_path}/client.time.measurement.csv", "w") as f:
                f.write(time_data)

            return True
        except Exception as e:
            print(f"Error retrieving time measurement: {e}")
            return False

    def get_clean_output(self, output_path):
        """
        Returns the time measurement as a string.
        :return: The time measurement as a string.
        """
        results = self._config.copy()
        results["space_csv_file"] = output_path + "/client.space.measurement.csv"
        results["time_csv_file"] = output_path + "/client.time.measurement.csv"
        return results
