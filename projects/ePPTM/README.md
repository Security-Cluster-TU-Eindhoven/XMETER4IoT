# ePPTM

This folder contains the configuration and setup for testing the extended Privacy-Preserving Trajectory Matching (ePPTM) protocol using the IoT testing framework.

ePPTM is a privacy-preserving protocol for trajectory matching in UAV systems. The protocol enables collision detection between UAVs while protecting the privacy of their trajectories through cryptographic techniques.

**Paper:** [Extended Privacy-Preserving Trajectory Matching for UAVs](https://doi.org/10.1109/JIOT.2025.3556472)

---

## Application description

The ePPTM application consists of two main components:
- **Server:** Processes encrypted trajectory data and performs the server-side computations for privacy-preserving trajectory matching
- **Client:** Sends encrypted trajectory information to the server for collision detection

The framework tests various aspects of ePPTM:
- **Time measurements:** Internal timing measurements for server and client operations
- **Power measurements:** Energy consumption analysis using PPK2
- **RAM measurements:** Memory usage monitoring during protocol execution

---

## Hardware Requirements

- Raspberry Pi devices (at least 2)
  - Server device (e.g., at 192.168.0.100)
  - Client device (e.g., at 192.168.0.101)
- (Optional) Nordic PPK2 for power measurements
- Network connectivity between devices

---

## Setup

1. **Prepare the Raspberry Pi devices:**
   - Set up SSH access on both devices
   - Install the ePPTM implementation (pptm-uav-poc repository)
   - Prepare collision datasets in the appropriate format (CSV)

2. **Configure network access:**
   - Ensure devices are accessible via SSH from the host machine
   - Verify IP addresses match those in the configuration files
   - Test SSH connections with the provided credentials

3. **Install framework dependencies:**
   - Ensure the Python testing framework is set up
   - Install required measurement modules (see main framework README)

4. **Prepare datasets:**
   - Place collision datasets in the appropriate directory on the server device
   - Default path: `/home/pi/Documents/pptm-uav-poc/data/collision.csv`

---

## Running


For all measurements (time, power, and RAM):
```bash
python3 src/main.py config/epptm.json
```


---

## Configuration

The configuration files specify:
- **Device connections:** SSH credentials and network addresses for each Raspberry Pi
- **Test parameters:** Dataset paths and indices for trajectory data
- **Measurements:** Which metrics to collect (time, power, RAM)
- **Run commands:** The specific ePPTM commands to execute on each device

Key parameters in the configuration:
- `dataset`: Path to the CSV file containing trajectory data
- `dataset_index`: Which entry in the dataset to use for testing
- `run_command`: Includes the cryptographic keys used by the protocol
