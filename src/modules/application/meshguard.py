import re

from ...measurement import Measurement


# Integration of the four MeshGuard paper experiments into XMETER4IoT.
#
# Every config declares two devices:
#   device 1 = Raspberry Pi border-router host (SSH)
#   device 2 = nRF52833 MTD end device (UART)
#
# The configs are split by the testbed state each one needs:
#   meshguard.json -> exp1 + exp3 baseline / scenario_1 / scenario_3
#   meshguard_exp2.json -> exp2
#   meshguard_s2.json -> exp3 scenario_2
#   meshguard_s4.json -> exp3 scenario_4
#   meshguard_exp4.json -> exp4


# Experiment 1 - malicious incoming traffic (Pi/SSH only).
# The Pi's run_command runs `nc -z ... 23` from the server and attacker containers
# against the MTD and writes the success counts to /tmp; this measurement reads
# them back with copy_from.

# Note: Before a run, double-check the MTD's current IP with `ot ipaddr`: it can change
# on a fresh join, and the run_command targets it.
@register_measurement("Meshguard.telnet_block_test")
class TelnetBlockTest(Measurement):
    def prepare(self):
        return

    def during_run(self):
        return

    def after_run(self):
        return

    def get_measurement(self, output_path):
        try:
            self._attacker_syn    = self._device.copy_from('exp1_attacker_syn_sent').strip()
            self._attacker_synack = self._device.copy_from('exp1_attacker_synack_received').strip()
            self._server_syn      = self._device.copy_from('exp1_server_syn_sent').strip()
            self._server_synack   = self._device.copy_from('exp1_server_synack_received').strip()
            return True
        except Exception as e:
            print(f"[TelnetBlockTest] failed to retrieve counts: {e}")
            return False

    def get_clean_output(self, output_path):
        o = self._config.copy()
        o["attacker"] = {"syn_sent": getattr(self, "_attacker_syn", ""),
                         "synack_received": getattr(self, "_attacker_synack", "")}
        o["server"]   = {"syn_sent": getattr(self, "_server_syn", ""),
                         "synack_received": getattr(self, "_server_synack", "")}
        return o


# Experiment 2 - malicious outgoing traffic (declarative UART).
# The MTD pings an allowed host (manager) and a disallowed one (victim) through
# its ot shell; the reply counts come straight from OpenThread's ping summary.
# The manager ping is the control: replies to the manager but none to the victim
# mean MeshGuard is dropping the disallowed traffic.
#
# Note: enroll the device with the ICMP policy (mud_ping.json) first.
@register_measurement("Meshguard.icmp_flood_test")
class IcmpFloodTest(Measurement):
    SUM_RE = re.compile(r"(\d+)\s+packets transmitted,\s+(\d+)\s+packets received")

    def prepare(self):
        self._results = {}

    def during_run(self):
        pass

    def after_run(self):
        pass

    def _ping(self, label, dst_ip, size, count, interval):
        try:
            buf = self._device.copy_from(f"ping {dst_ip} {size} {count} {interval}\r")
        except Exception as e:
            print(f"[IcmpFloodTest] {label} ping failed: {e}")
            buf = ""
        m = self.SUM_RE.search(buf)
        sent     = int(m.group(1)) if m else 0
        received = int(m.group(2)) if m else 0
        print(f"[IcmpFloodTest] {label}: sent={sent} received={received} summary_seen={bool(m)}")
        return {"dst": dst_ip, "sent": sent, "received": received, "summary_seen": bool(m)}

    def get_measurement(self, output_path):
        size       = int(self._config.get("ping_size", 8))
        count      = int(self._config.get("count", 30))
        interval   = self._config.get("interval", 0.1)
        manager_ip = self._config.get("manager_ip", "fd99:aaaa:bbbb:200::2")
        victim_ip  = self._config.get("victim_ip",  "fd99:aaaa:bbbb:300::2")
        self._results = {
            "manager": self._ping("manager (allowed)", manager_ip, size, count, interval),
            "victim":  self._ping("victim (blocked)",  victim_ip,  size, count, interval),
        }
        return True

    def get_clean_output(self, output_path):
        r       = getattr(self, "_results", {})
        manager = r.get("manager", {})
        victim  = r.get("victim", {})
        victim_blocked    = bool(victim)  and victim.get("summary_seen") and victim.get("received") == 0
        manager_reachable = bool(manager) and manager.get("received", 0) > 0
        o = self._config.copy()
        o["manager"] = manager
        o["victim"]  = victim
        o["verdict"] = {
            "victim_blocked":      victim_blocked,
            "manager_reachable":   manager_reachable,
            "meshguard_effective": victim_blocked and manager_reachable,
        }
        print(f"[IcmpFloodTest] victim_blocked={victim_blocked} "
              f"manager_reachable={manager_reachable} "
              f"meshguard_effective={victim_blocked and manager_reachable}")
        return o


# Experiment 3 - latency overhead (declarative UART).
# Drives `ot ping` on the MTD and parses the per-reply time=...ms values into an
# RTT sample list (the CDF), plus OpenThread's own min/avg/max and packet loss.
# target_ip = "AUTO_LEADER" resolves to the border router (the leader anycast
# address), read live from the MTD's own mesh-local prefix.
@register_measurement("Meshguard.latency_overhead_test")
class LatencyOverheadTest(Measurement):
    RTT_RE  = re.compile(r"time=([\d.]+)")
    SUM_RE  = re.compile(r"(\d+)\s+packets transmitted,\s+(\d+)\s+packets received")
    MAM_RE  = re.compile(r"min/avg/max\s*=\s*([\d.]+)/([\d.]+)/([\d.]+)")
    LOSS_RE = re.compile(r"loss\D+([\d.]+)\s*%")

    def prepare(self):
        self._buf = ""

    def during_run(self):
        pass

    def after_run(self):
        pass

    def _resolve_leader(self):
        out = self._device.copy_from("ipaddr\r")
        for i in out.split():
            if ":0:ff:fe00:" in i:
                prefix = ":".join(i.split(":")[:4])
                return f"{prefix}:0:ff:fe00:fc00"
        return None

    def get_measurement(self, output_path):
        target = self._config.get("target_ip", "fd99:aaaa:bbbb:200::2")
        if str(target).upper() == "AUTO_LEADER":
            target = self._resolve_leader() or target
            print(f"[LatencyOverheadTest] AUTO_LEADER -> {target}")
        size     = int(self._config.get("ping_size", 8))
        count    = int(self._config.get("count", 100))
        interval = self._config.get("interval", 0.05)
        try:
            self._buf = self._device.copy_from(f"ping {target} {size} {count} {interval}\r")
        except Exception as e:
            print(f"[LatencyOverheadTest] ping failed: {e}")
            self._buf = ""
        n_samples = len(self.RTT_RE.findall(self._buf))
        summary_seen = bool(self.SUM_RE.search(self._buf))
        print(f"[LatencyOverheadTest] {n_samples} RTT sample(s), summary_seen={summary_seen}")
        if not summary_seen:
            print("[LatencyOverheadTest] WARNING: no summary -  target unreachable/stale "
                  "or ping exceeded the ~10 s window")
        return True

    def get_clean_output(self, output_path):
        samples = [float(x) for x in self.RTT_RE.findall(self._buf)]
        sorted_samples = sorted(samples)
        min_avg_max = self.MAM_RE.search(self._buf)
        loss = self.LOSS_RE.search(self._buf)
        median = sorted_samples[len(sorted_samples) // 2] if sorted_samples else None
        min_avg_max_vals = [float(min_avg_max.group(i)) for i in (1, 2, 3)] if min_avg_max else None
        loss_pct = float(loss.group(1)) if loss else None
        print(f"[LatencyOverheadTest] scenario={self._config.get('scenario', '?')} "
              f"n={len(samples)} median={median} ms min/avg/max={min_avg_max_vals} ms loss={loss_pct}%")
        o = self._config.copy()
        o["scenario"]        = self._config.get("scenario", "unspecified")
        o["target"]          = self._config.get("target_ip")
        o["samples_ms"]      = samples
        o["median_ms"]       = median
        o["rtt_min_avg_max"] = min_avg_max_vals
        o["packet_loss_pct"] = loss_pct
        o["latency_ok"] = bool(samples) and (loss_pct is None or loss_pct < 50.0)
        return o


# Experiment 3 - Pi/SSH side, paired with LatencyOverheadTest.
# Reads the SDN switch's installed flow-rule count (written to /tmp by the Pi's
# run_command) and checks it against the scenario's expected range. This is what
# certifies the switch was in the intended state when the latency was sampled.]
@register_measurement("Meshguard.switch_flow_count")
class SwitchFlowCount(Measurement):
    def prepare(self):
        pass

    def during_run(self):
        pass

    def after_run(self):
        pass

    def get_measurement(self, output_path):
        try:
            raw = self._device.copy_from("exp3_flow_count").strip()
            m = re.search(r"\d+", raw)
            self._flows = int(m.group()) if m else None
            print(f"[SwitchFlowCount] flow count = {self._flows}")
            return self._flows is not None
        except Exception as e:
            print(f"[SwitchFlowCount] could not read flow count: {e}")
            self._flows = None
            return False

    def get_clean_output(self, output_path):
        flows = getattr(self, "_flows", None)
        lo = self._config.get("expect_flow_min")
        hi = self._config.get("expect_flow_max")
        o = self._config.copy()
        o["flow_count"] = flows
        if lo is not None or hi is not None:
            ok = (flows is not None
                  and (lo is None or flows >= lo)
                  and (hi is None or flows <= hi))
            o["expected_flow_range"] = [lo, hi]
            o["flow_count_ok"] = ok
            print(f"[SwitchFlowCount] scenario={self._config.get('scenario', '?')} "
                  f"flow_count={flows} expected=[{lo},{hi}] -> {'ok' if ok else 'WRONG STATE'}")
        return o


# Experiment 4 - rule-set scalability (Pi/SSH only).
#
# The paper models the rule count as n = (A+2)*p*B (A = ACEs, p = ports per
# switch, B = border routers; +2 = the deny-by-default rules) = 30*B for A=8, p=3.
# We reproduce this on one switch instead of many border routers: adding a border
# router and adding a device each add the same (A+2)*p rules, so our per-device
# slope equals the paper's per-border-router coefficient.
#
# Note: every /enroll rewrites faucet.yaml, so back it up first.
@register_measurement("Meshguard.scalability_test")
class ScalabilityTest(Measurement):
    def prepare(self):
        self._rows = []

    def during_run(self):
        pass

    def after_run(self):
        pass

    def get_measurement(self, output_path):
        try:
            raw = self._device.copy_from("exp4_scalability")
        except Exception as e:
            print(f"[ScalabilityTest] could not read sweep file: {e}")
            return False
        self._rows = []
        for line in raw.splitlines():
            parts = line.split(",")
            if len(parts) == 2 and parts[0].strip().isdigit() and parts[1].strip().isdigit():
                self._rows.append((int(parts[0]), int(parts[1])))
        print(f"[ScalabilityTest] parsed {len(self._rows)} sweep point(s): {self._rows}")
        return len(self._rows) >= 2

    @staticmethod
    def _fit(points):
        n = len(points)
        sx  = sum(x for x, _ in points)
        sy  = sum(y for _, y in points)
        sxx = sum(x * x for x, _ in points)
        sxy = sum(x * y for x, y in points)
        denom = n * sxx - sx * sx
        if denom == 0:
            return None, None, None
        slope = (n * sxy - sx * sy) / denom
        intercept = (sy - slope * sx) / n
        mean_y = sy / n
        ss_tot = sum((y - mean_y) ** 2 for _, y in points)
        ss_res = sum((y - (slope * x + intercept)) ** 2 for x, y in points)
        r2 = 1 - ss_res / ss_tot if ss_tot else 1.0
        return slope, intercept, r2

    def get_clean_output(self, output_path):
        aces   = int(self._config.get("aces", 8))
        ports  = int(self._config.get("ports", 3))
        max_br = int(self._config.get("max_border_routers", 10))    
        r2_min = self._config.get("linear_r2_min", 0.95)
        predicted_slope = (aces + 2) * ports

        slope, intercept, r2 = self._fit(self._rows) if len(self._rows) >= 2 else (None, None, None)
        o = self._config.copy()
        o["measured_points"]  = [list(p) for p in self._rows]
        o["rules_per_device"] = slope
        o["intercept"]        = intercept
        o["r_squared"]        = r2
        o["analytical_model"] = {"formula": "n = (A+2)*p*B", "A": aces, "ports": ports,
                                 "predicted_rules_per_router": predicted_slope}
        if slope is not None:
            o["projection_per_border_router"] = [[b, round(intercept + slope * b, 1)]
                                                 for b in range(1, max_br + 1)]
        o["scalability_linear"] = bool(r2 is not None and r2 >= r2_min
                                       and slope is not None and slope >= 1.0)
        print(f"[ScalabilityTest] rules/device={slope} (paper predicts {predicted_slope}) "
              f"r2={r2} linear={o['scalability_linear']}")
        return o
