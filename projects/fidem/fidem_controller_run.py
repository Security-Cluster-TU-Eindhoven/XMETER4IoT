#!/usr/bin/env python3
"""
Controller-side helper for XMETER4IoT + FIDEM integration.

What it does:
  1. Clears any stale log file 
  2. Starts the Kea DHCP server
  3. Polls the log file until the FIDEM controller has completed N rounds
  4. Copies the finished log to /tmp/fidem_controller.log so that XMETER4IoT
     can retrieve it via SSH copy_from('fidem_controller.log').

Usage:
  python3 fidem_controller_run.py \\
      --rounds 100 \\
      --log /path/to/fidem_log.txt \\
      --iface wlan0 \\
      --kea-wrapper /path/to/kea_wrapper.py
"""

import argparse
import os
import shutil
import subprocess
import sys
import time

OUTPUT_PATH = '/tmp/fidem_controller.log'
POLL_INTERVAL_S = 1.0
MAX_WAIT_S = 600 


def wait_for_completion(log_path: str, timeout: float) -> bool:
    """
    Poll log_path until it contains a 'Median time:' line.
    The FIDEM controller writes this line exactly once, after all N_ROUNDS
    are complete
    """
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with open(log_path, 'r') as f:
                if 'Median time:' in f.read():
                    return True
        except FileNotFoundError:
            pass
        time.sleep(POLL_INTERVAL_S)
    return False


def main():
    parser = argparse.ArgumentParser(description='FIDEM controller run wrapper for XMETER4IoT.')
    parser.add_argument('--rounds',      type=int, required=True, help='Number of rounds (N_ROUNDS / N_RUNS)')
    parser.add_argument('--log',         required=True,           help='FIDEM log file path (g_path)')
    parser.add_argument('--iface',       required=True,           help='AP interface name')
    parser.add_argument('--kea-wrapper', required=True,           help='Path to kea_wrapper.py')
    args = parser.parse_args()

    # Clear stale logs so a failed run never reports a previous run's data
    if os.path.exists(args.log):
        open(args.log, 'w').close()
        print(f'[fidem_run] Cleared stale log at {args.log}')
    if os.path.exists(OUTPUT_PATH):
        os.remove(OUTPUT_PATH)
        print(f'[fidem_run] Removed stale output at {OUTPUT_PATH}')

    # Start Kea
    print(f'[fidem_run] Starting Kea on interface {args.iface} ...')
    result = subprocess.run(
        ['python3', args.kea_wrapper, '--iface', args.iface],
        capture_output=True, text=True
    )
    print(result.stdout.strip())
    if result.returncode != 0:
        print(f'[fidem_run] ERROR: kea_wrapper.py exited {result.returncode}:\n{result.stderr}')
        sys.exit(1)

    # Wait for N_ROUNDS to finish
    print(f'[fidem_run] Waiting for {args.rounds} rounds (up to {MAX_WAIT_S}s) ...')
    if not wait_for_completion(args.log, MAX_WAIT_S):
        print(f'[fidem_run] ERROR: Timed out waiting for "Median time:" line in {args.log}')
        sys.exit(2)

    # Deliver log to fixed path for XMETER4IoT retrieval
    shutil.copy(args.log, OUTPUT_PATH)
    print(f'[fidem_run] Complete. Log saved to {OUTPUT_PATH}')


if __name__ == '__main__':
    main()
