# FIDEM ZKP Experiment

This folder contains the configuration and controller script for a timing experiment
that measures the computational overhead introduced by the FIDEM ZKP authentication
protocol compared to standard DHCP. The experiment was run as part of an MSc thesis
at TU/e and uses xmeter4iot to orchestrate measurements across an ESP32-S3 device
and a Kea DHCPv4 server running the FIDEM hook.

The experiment runs four protocol variants: vanilla DHCP (baseline), FIDEM ZKP,
X.509 with TLS, and X.509 with HTTP. For each variant, 100 DHCP cycles are
performed and the median time is recorded from two perspectives: the device side
(measured on the ESP32 in milliseconds) and the server side (measured inside the
Kea hook in nanoseconds).

## Files

### config/fidem_time.json

Main experiment config used by xmeter4iot. Defines two devices (SSH to the
controller and UART to the ESP32) and runs all four tests back to back. Before
each test, xmeter4iot sends mode-switching commands to the ESP32 over UART
(for example IN MUD 0 for vanilla DHCP, or IN TLS 1 for x509_tls) so the same
firmware binary covers all four modes without reflashing.

### config/fidem_zkp.json

Simplified config that runs only the fidem_zkp test. Useful for quick validation
or for re-running a single test without going through all four.

### projects/fidem/fidem_controller_run.py

The script that runs on the controller side via SSH during each test. It first
clears any stale log files so that a failed test cannot report data from a
previous run. It then starts the Kea DHCP server by calling kea_wrapper.py,
which waits for the ESP32 to associate with the WiFi AP before opening Kea raw
socket. Once Kea is running, the script polls the FIDEM hook log file at
/var/lib/kea/fidem/log.txt every second until the line Median time: appears,
which the hook writes after completing all 100 rounds. The finished log is then
copied to /tmp/fidem_controller.log where xmeter4iot retrieves it over SSH.

## Results

These are the median values from the final experiment run with 100 rounds each.

| Test | Server-side median | Device-side median |
|---|---|---|
| vanilla_dhcp | 6.85 ms | 1499 ms |
| fidem_zkp | 11.53 ms | 1499 ms |
| x509_tls | 6.51 ms | 1499 ms |
| x509_http | 8.34 ms | 1498 ms |

The device-side timing is identical across all four tests because the ESP32
performs the same standard DHCP handshake in all modes. The authentication
overhead falls entirely on the server. FIDEM ZKP adds approximately 4.7 ms
of server-side processing per DHCP cycle compared to vanilla DHCP, which is
higher than the X.509 alternatives but does not require a public key
infrastructure to be deployed.
