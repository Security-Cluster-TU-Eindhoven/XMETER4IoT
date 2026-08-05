# MeshGuard

Runs the four experiments from the [MeshGuard paper](https://arxiv.org/abs/2605.31326) through XMETER4IoT. The testbed itself is MeshGuard's own proof-of-concept (single border router); we only add the measurement classes and the JSON configs, no framework changes.

The measurement code lives in `src/modules/application/meshguard.py` (registered in `src/create_measurement.py`); the configs are in `config/`. This README is about running them.

---

## General Setup of the testbed

| Role | Hardware | Reached over |
|------|----------|--------------|
| End device (Thread MTD) | nRF52833, `mt-cli` firmware | UART `/dev/ttyACM0` |
| RCP for the border router | nRF52840 over USB | used by the Pi |
| Border router host | Raspberry Pi: `thread-br` container, OVS switch, `server` + `attacker` containers | all accessed via SSH |
| Control plane | Laptop: Faucet, MUD manager (`:5000`), MUD file server containers | local to the laptop used |

XMETER4IoT runs on the laptop. Code for the end device (MTD), border router and the Docker setup are in `../../../faucet-config/`. It is important to set up the testbed first and confirm the MTD has joined before running anything from this README. When the MTD joins the Thread, run `ot ipaddr` to verify the OMR IP of the MTD, then running `ot state` on the MTD itself should return `child`. It could also be checked by running the following command in a shell on the Pi: `docker exec thread-br ot-tcl child table`, which should return the IP of the MTD that joined.

(For more info on the setup, please read documentation on MeshGuard.)

Note: Some IPs are hardcoded in the configs, so they need to be fixed if your setup differs:
- Pi: `192.168.0.248` (SSH user `georgi`)
- Laptop MUD manager: `192.168.0.33:5000`
- MTD OMR IP address: check with `ot ipaddr`on the MTD itself, it changes on a fresh join

---

## Running

From the XMETER4IoT repo root:

First activate the venv, and then run the config for the particular experiment(s) (in this case meshguard.json):

```bash
source venv/bin/activate
python -m src.main meshguard.json
```

Per-test results should land in `files/<config>/outputs/<test_id>.json`.

Each config targets one testbed state, so you set the state of the testbed by hand, then run the config for it. The following table pretty much summarizes all the configs and the necessary state for each of them:

| Config | Experiments | Required state |
|--------|-------------|----------------|
| `meshguard.json` | exp1 + exp3 baseline / scenario_1 / scenario_3 | Device enrolled with `mud.json`, Faucet enforcing MUD |
| `meshguard_exp2.json` | exp2 | Device re-enrolled with `mud_ping.json` (ICMP-only policy) |
| `meshguard_s2.json` | exp3 scenario_2 | Faucet in allow-all, i.e. you need to `cp faucet_allow_all.yaml faucet.yaml` |
| `meshguard_s4.json` | exp3 scenario_4 | MUD enforcing + rule set growth (enroll N devices) |
| `meshguard_exp4.json` | exp4 | You need to be in the same state as scenario_3 state |

Note: Before any UART run, make sure to close the minicom terminal (i.e. the terminal through which you connected the MTD).

Note #2: After reconfiguring Faucet (for exp 2, exp 3 scenario_2/4, exp4 specifically) the MTD sometimes loses its route for a few seconds, so it is good to verify before running using the following command:

```bash
docker exec server ping6 -c2 <device-OMR>
```
If this fails, re-attach the MTD using: `ot thread stop` and then `ot thread start`.

`flow_count_ok` / `latency_ok` (booleans) in the output will also flag if a bad run occurred.

---

## Experiments

**exp1 - incoming traffic (`Meshguard.telnet_block_test`, Pi/SSH).** The Pi's `run_command` opens Telnet (`nc -z … 23`) from the `server` and `attacker` containers to the MTD and writes the success counts to `/tmp`. The measurement reads them back. Expected result is server 5/5 (allowed), attacker 5/0 (blocked).
**Note:** Check the MTD's IP with `ot ipaddr` first since `child_ip` in the config must match.

**exp2 - outgoing traffic (`Meshguard.icmp_flood_test`, UART).** (As mentioned above, the device must be enrolled with the ICMP-only `mud_ping.json`.) The MTD pings the manager (allowed) and the victim (blocked) over its `ot` shell. The reply counts come straight from OpenThread's ping summary. Expect result is: manager 30/30, victim 30/0, giving `verdict.meshguard_effective: true`.

**exp3 - latency overhead (`latency_overhead_test` + `switch_flow_count`).** Two paired measurements per run: RTT over 100 echo requests on the MTD (UART), and the OVS flow count on the Pi (SSH) that verifies the switch state. The experiment is run across five scenarios (baseline / 1 / 2 / 3 / 4). Medians should cluster (~29–33 ms here) regardless of rule-set size. `baseline` uses `target_ip: "AUTO_LEADER"` to self-resolve to the border router.

**exp4 - scalability (`Meshguard.scalability_test`, Pi/SSH).** The Pi enrolls fake devices (from 1 to 10) one at a time and records the flow count after each (`sleep 7` between enrolls so Faucet's reload settles). The measurement least-squares-fits the line and checks the slope against the paper's `n = (A+2)·p·B` model (= 30 for A=8, p=3). Expect approximately 30 rules per device.

**Note:** exp4 rewrites `faucet.yaml` on the laptop (enrolls 10 fake devices), so make sure you back it up before and restore it after:

```bash
cp faucet.yaml faucet.yaml.bak   # before
cp faucet.yaml.bak faucet.yaml   # after, then restart Faucet
```

Same applies to experiment 3 scenario_2 and scenario_4.