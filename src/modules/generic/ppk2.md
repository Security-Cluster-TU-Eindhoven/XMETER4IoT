# PPK2
This module provides an automated energy measurement tool for the [Nordic Semiconductors Power Profiler Kit II (PPK2)](https://docs.nordicsemi.com/bundle/ug_ppk2). 
Rather than the [official GUI](https://github.com/NordicSemiconductor/pc-nrfconnect-ppk), this module uses the [3rd party Python API](https://github.com/IRNAS/ppk2-api-python).
Note that it does not have enough power to perform energy measurements for a Raspberry Pi.

The PPK2 has a logic port consisting of 8 input pins by which the device under test (DUT) can communicate its state (e.g., what phase of the protocol the system is in). This allows the measurement to be precisely aligned in 256 states, fully automatically.
To make use of the require the DUT to feature (up to) 8 digital output pins.

## Prerequisites

- Connect the PPK2 to the DUT in [source meter mode](https://docs.nordicsemi.com/bundle/ug_ppk2/page/UG/ppk/measure_current_source_meter.html) using `VOUT` and `GND`.
- If using the logic port
  - Ensure the device is sending signals on the digital pins.
  - [Connect the logic port](https://docs.nordicsemi.com/bundle/ug_ppk2/page/UG/ppk/logic_port.html).
  - If some pins are unused, ground these.
- Connect the PPK2 to the host system. This connection will use serial (Linux: `/dev/ttyACMx`, macOS `ioreg -p IOUSB -l -b | grep -E "@|PortNum|USB Serial Number"` and `/dev/tty.usbmodemx`, Windows `COMx`)

## Configuration
```json
{
    "name": "ppk2",
    "serial_port": "/dev/ttyACM0",
    "use_logic_port": true,
    "source_voltage": 3.3
}
```

If `use_logic_port` is set to `true`, energy usage will be reported split by the state of the logic port. Logic port configurations with less than 0.1% of the total energy consumption are not reported.

Digital outputs are converted to integer:
```
D0 + (D1 << 1) + (D2 << 2) + (D3 << 3) + (D4 << 4) + (D5 << 5) + (D6 << 6) + (D7 << 7)
```