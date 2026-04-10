from ...measurement import Measurement
from ...experiment_modifier import ExperimentModifier
from ...decorators import register_measurement, register_experiment_modifier

@register_measurement("PICO.client")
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
        
        try:
            imm_attribute_values = []
            parts = self._data_immediate.split('|')[1:]  # Skip the initial part
            for part in parts:
                key, value = part.split(';')
                imm_attribute_values.append({"key": key, "value": int(value)})

            risk_attribute_values = []
            parts = self._data_risk.split('|')[1:]  # Skip the initial part
            for part in parts:
                key, value = part.split(';')
                risk_attribute_values.append({"key": key, "value": int(value)})

            layer_attribute_values = []
            parts = self._data_layer.split('|')[1:]  # Skip the initial part
            for part in parts:
                key, value = part.split(';')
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
        except Exception as e:
            print(f"Error processing PICO output: {e}")
            output = self._config.copy()
            output['output'] = {
                "raw_immediate": self._data_immediate,
                "raw_risk": self._data_risk,
                "raw_layer": self._data_layer,
                "raw_setup": self._time_setup,
                "error": str(e)
            }
            return output
    
@register_measurement("PICO.ap_time")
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
    
@register_experiment_modifier("PICO.generate_inputs")
class GenerateInputs(ExperimentModifier):
    """
    Generates input files (graph, policy, settings) for PICO experiments.
    
    This modifier takes parameters like depth and nr_of_attributes from the experiment
    and generates the necessary tree structure, policy, and settings files that are distributed
    to the AP (dev_1) and server (dev_2) devices.
    
    Calls the existing graph_gen.py script in projects/pico/server/prepare.
    """
    
    def __init__(self):
        super().__init__()
    
    def modify(self, experiment, test_suite_name):
        """
        Generate PICO input files based on experiment parameters.
        
        Extracts depth and nr_of_attributes parameters from the experiment,
        calls the graph_gen.py script to generate files, and dynamically adds
        the generated file paths to each device's parameters.
        
        :param experiment: The experiment dictionary
        :param test_suite_name: The name of the test suite (config file name without extension).
                               Used to determine the correct directory for writing input files.
        :return: Modified experiment with generated input files and updated parameters
        """
        import subprocess
        import string
        import random
        from pathlib import Path
        
        # Extract parameters from experiment
        test_id = experiment.get("test_id", "unknown")
        experiment_id = experiment.get("experiment_id", 0)
        
        # Find parameters across all devices
        depth = None
        nr_of_attributes = None
        
        for device in experiment["devices"]:
            for input_param in device.get("inputs", []):
                if input_param["name"] == "depth":
                    depth = input_param["value"]
                elif input_param["name"] == "nr_of_attributes":
                    nr_of_attributes = input_param["value"]
        
        if depth is None or nr_of_attributes is None:
            print("Warning: Missing required parameters (depth, nr_of_attributes) for PICO input generation")
            return experiment
        
        # Generate unique file name based on parameters and experiment_id
        file_name = f"d{depth}_a{nr_of_attributes}_exp{experiment_id}"
        
        # Define output directory structure using test_suite_name
        base_dir = Path(f"files/{test_suite_name}/inputs/{test_id}/exp_{experiment_id}")
        
        # Create output directory
        base_dir.mkdir(parents=True, exist_ok=True)
        
        # Prepare parameters for graph_gen.py script
        attributes = sorted(list(string.ascii_lowercase[:nr_of_attributes]))
        
        # Generate random risk values for each attribute
        random_values = [random.uniform(0.6, 1.0) for _ in range(nr_of_attributes)]
        
        # Call graph_gen.py script
        script_path = Path("projects/pico/server/prepare/graph_gen.py")
        
        cmd = [
            "python3",
            str(script_path),
            "-a", *attributes,
            "-b", *["2"] * nr_of_attributes,
            "-d", *[str(depth)] * nr_of_attributes,
            "-r", *[format(v, '.1f') for v in random_values],
            "-f", file_name,
            "-tj", "mix",
            "-pj", "pov",
            "-oa", "1",
            "-o", str(base_dir) + "/"
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            if result.stdout:
                print(f"Graph generation output: {result.stdout}")
        except subprocess.CalledProcessError as e:
            print(f"Error generating PICO input files: {e}")
            print(f"stderr: {e.stderr}")
            return experiment
        except Exception as e:
            print(f"Unexpected error calling graph_gen.py: {e}")
            return experiment
        
        # Define file paths
        dev_1_dir = base_dir.joinpath("dev_1")
        dev_2_dir = base_dir.joinpath("dev_2")

        graph_file_1 = str(dev_1_dir.joinpath(f"{file_name}_graph.json"))
        settings_file = str(dev_1_dir.joinpath(f"{file_name}_settings.toml"))
        graph_file_2 = str(dev_2_dir.joinpath(f"{file_name}_graph.json"))
        policy_file = str(dev_2_dir.joinpath(f"{file_name}_policy.txt"))

        # Dynamically add parameters to device_parameters arrays
        for device in experiment["devices"]:
            if device["device_id"] == 1:  # AP
                if "inputs" not in device:
                    device["inputs"] = []
                device["inputs"].append({
                    "name": "graph",
                    "type": "string",
                    "value": graph_file_1,
                    "file": True
                })
                device["inputs"].append({
                    "name": "settings",
                    "type": "string",
                    "value": settings_file,
                    "file": True
                })
            elif device["device_id"] == 2:  # Server
                if "inputs" not in device:
                    device["inputs"] = []
                device["inputs"].append({
                    "name": "graph",
                    "type": "string",
                    "value": graph_file_2,
                    "file": True
                })
                device["inputs"].append({
                    "name": "policy",
                    "type": "string",
                    "value": policy_file,
                    "file": True
                })
        
        return experiment


class GenerateApplicableInputs(GenerateInputs):
    """
    Generates PICO input files where every policy targets the client's exact
    attribute values or a more general ancestor node in the attribute tree.

    This is identical to GenerateInputs except that it passes ``--all_applicable 1``
    to graph_gen.py, ensuring all generated policies are guaranteed to match the
    client's token (the policy either names the client's leaf value directly, or
    a more general ancestor, so the token always satisfies the policy condition).
    """

    def modify(self, experiment, test_suite_name):
        import subprocess
        import string
        import random
        from pathlib import Path

        test_id = experiment.get("test_id", "unknown")
        experiment_id = experiment.get("experiment_id", 0)

        depth = None
        nr_of_attributes = None

        for device in experiment["devices"]:
            for input_param in device.get("inputs", []):
                if input_param["name"] == "depth":
                    depth = input_param["value"]
                elif input_param["name"] == "nr_of_attributes":
                    nr_of_attributes = input_param["value"]

        if depth is None or nr_of_attributes is None:
            print("Warning: Missing required parameters (depth, nr_of_attributes) for PICO applicable input generation")
            return experiment

        file_name = f"d{depth}_a{nr_of_attributes}_exp{experiment_id}"
        base_dir = Path(f"files/{test_suite_name}/inputs/{test_id}/exp_{experiment_id}")
        base_dir.mkdir(parents=True, exist_ok=True)

        attributes = sorted(list(string.ascii_lowercase[:nr_of_attributes]))
        random_values = [random.uniform(0.6, 1.0) for _ in range(nr_of_attributes)]

        script_path = Path("projects/pico/server/prepare/graph_gen.py")

        cmd = [
            "python3",
            str(script_path),
            "-a", *attributes,
            "-b", *["2"] * nr_of_attributes,
            "-d", *[str(depth)] * nr_of_attributes,
            "-r", *[format(v, '.1f') for v in random_values],
            "-f", file_name,
            "-tj", "mix",
            "-pj", "pov",
            "-aa", "1",
            "-o", str(base_dir) + "/"
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            if result.stdout:
                print(f"Graph generation output: {result.stdout}")
        except subprocess.CalledProcessError as e:
            print(f"Error generating PICO applicable input files: {e}")
            print(f"stderr: {e.stderr}")
            return experiment
        except Exception as e:
            print(f"Unexpected error calling graph_gen.py: {e}")
            return experiment

        dev_1_dir = base_dir.joinpath("dev_1")
        dev_2_dir = base_dir.joinpath("dev_2")

        graph_file_1 = str(dev_1_dir.joinpath(f"{file_name}_graph.json"))
        settings_file = str(dev_1_dir.joinpath(f"{file_name}_settings.toml"))
        graph_file_2 = str(dev_2_dir.joinpath(f"{file_name}_graph.json"))
        policy_file = str(dev_2_dir.joinpath(f"{file_name}_policy.txt"))

        for device in experiment["devices"]:
            if device["device_id"] == 1:  # AP
                if "inputs" not in device:
                    device["inputs"] = []
                device["inputs"].append({
                    "name": "graph",
                    "type": "string",
                    "value": graph_file_1,
                    "file": True
                })
                device["inputs"].append({
                    "name": "settings",
                    "type": "string",
                    "value": settings_file,
                    "file": True
                })
            elif device["device_id"] == 2:  # Server
                if "inputs" not in device:
                    device["inputs"] = []
                device["inputs"].append({
                    "name": "graph",
                    "type": "string",
                    "value": graph_file_2,
                    "file": True
                })
                device["inputs"].append({
                    "name": "policy",
                    "type": "string",
                    "value": policy_file,
                    "file": True
                })

        return experiment