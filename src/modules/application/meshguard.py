import requests
from ...measurement import Measurement
from ...experiment_modifier import ExperimentModifier

@register_measurement("Meshguard.telnet_block_test")
class TelnetBlockTest(Measurement):
    def prepare(self):
        print(f"[TelnetBlockTest] prepare() — device_id={self._device_id} "
              f"experiment_id={self._experiment_id}")
        return

    def during_run(self):
        print(f"[TelnetBlockTest] during_run() — run_command is executing on the Pi")
        return

    def after_run(self):
        print(f"[TelnetBlockTest] after_run() — run_command finished")
        return

    def get_measurement(self, output_path):
        print(f"[TelnetBlockTest] get_measurement() — fetching 4 counter files from Pi:/tmp/")
        try:
            self._attacker_syn        = self._device.copy_from('exp1_attacker_syn_sent').strip()
            self._attacker_synack     = self._device.copy_from('exp1_attacker_synack_received').strip()
            self._server_syn          = self._device.copy_from('exp1_server_syn_sent').strip()
            self._server_synack       = self._device.copy_from('exp1_server_synack_received').strip()
            return True
        except Exception as e:
            print(f"[TelnetBlockTest] failed to retrieve counts: {e}")
            return False

    def get_clean_output(self, output_path):
        attacker_syn    = getattr(self, "_attacker_syn",    "")
        attacker_synack = getattr(self, "_attacker_synack", "")
        server_syn      = getattr(self, "_server_syn",      "")
        server_synack   = getattr(self, "_server_synack",   "")
        print(f"[TelnetBlockTest] get_clean_output() — attacker={attacker_syn}/{attacker_synack}, server={server_syn}/{server_synack}")
        o = self._config.copy()
        o["attacker"] = {"syn_sent": attacker_syn, "synack_received": attacker_synack}
        o["server"]   = {"syn_sent": server_syn,   "synack_received": server_synack}
        return o

# @register_experiment_modifier("Meshguard.enroll_device")
# class EnrollDevice(ExperimentModifier):
#     """
#     Bridges the WIP MUD URL forwarding gap by POSTing /enroll to mud-manager
#     before each experiment. Reads child_ip directly from the device inputs.
#     """
#     MUD_URL    = "http://mudfileserver:3000/mud.json"
#     ENROLL_URL = "http://localhost:5000/enroll"

#     def modify(self, experiment, test_suite_name):
#         # Find child_ip in the first device's inputs
#         child_ip = None
#         for device in experiment["devices"]:
#             for input in device["inputs"]:
#                 if input["name"] == "child_ip":
#                     child_ip = input["value"]
#                     break
#             if child_ip:
#                 break

#         if not child_ip:
#             print("[EnrollDevice] child_ip not provided; skipping /enroll")
#             return experiment

#         try:
#             r = requests.post(
#                 self.ENROLL_URL,
#                 json={"mud-url": self.MUD_URL, "ipaddress": child_ip},
#                 timeout=5,
#             )
#             print(f"[EnrollDevice] POST {self.ENROLL_URL} ipaddress={child_ip} -> {r.status_code}")
#         except Exception as e:
#             print(f"[EnrollDevice] POST {self.ENROLL_URL} FAILED: {e}")

#         return experiment
    