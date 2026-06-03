import requests
from ...measurement import Measurement
from ...experiment_modifier import ExperimentModifier

@register_measurement("Meshguard.connection_attempts")
class ConnectionAttempts(Measurement):
    def prepare(self):            # nothing, or reset counters
        return
    def during_run(self):         # the loop of nc attempts lives here (or in run_command)
        # out = self._device.run(   # self._device is the Pi SSH connection
        #     'for i in $(seq 100); do docker exec attacker '
        #     'nc -z -w1 fd71:...:6347 23 && echo OK; done | grep -c OK')
        # self._successes = out.strip()
        return
    def after_run(self): return
    def get_measurement(self, output_path):
        return True
    def get_clean_output(self, output_path):
        o = self._config.copy()
        o["output"] = self._successes
        return o

class EnrollDevice(ExperimentModifier):
    def modify(self, experiment, test_suite_name):
        # read the child IP from global params (or SSH into the Pi and grep OTBR logs)
        child_ip = experiment["global_parameters"][0]["value"]
        mud_url  = "http://mudfileserver:3000/mud.json"
        requests.post("http://localhost:5000/enroll",
                      json={"mud-url": mud_url, "ipaddress": child_ip})
        return experiment
