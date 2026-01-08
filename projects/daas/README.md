# DaaS

This folder contains the configuration and setup for testing the Drone-as-a-Service (DaaS) protocol using the IoT testing framework.

DaaS is a secure multi-party computation (SMC) protocol designed for privacy-preserving policy evaluation in IoT environments. The protocol enables attribute-based access control decisions to be computed securely between two parties without revealing their private inputs, using garbled circuits and the ABY framework.

**Paper:** [Privacy-Preserving Multi-Party Access Control for Third-Party UAV Services](https://doi.org/10.1145/3589608.3593837)

> **Note:** DaaS has been used primarily to validate the input generation capabilities of XMETER4IoT and is not yet fully verified for production use.

---

## Application description

The DaaS application implements secure policy evaluation using secure two-party computation:
- **Server (role 0):** Holds encrypted policy trees and evaluates access control policies
- **Client (role 1):** Submits encrypted attribute queries for policy evaluation

The protocol uses:
- Attribute-based policies with operators (smax, smin, wmax, wmin, po, do, fa, wea, not)
- Target-based policy trees with conditions
- XOR-based encryption of policy components and attributes
- ABY framework for secure computation

The framework can test:
- **Time measurements:** Execution time for policy evaluation on both server and client
- **Policy generation:** Automatic generation of random policy trees with configurable parameters
- **Scalability:** Testing with varying numbers of targets and query lengths

---

## Hardware Requirements

- Raspberry Pi devices (at least 2)
  - Server device (e.g., at 192.168.0.101) running ABY policy evaluation
  - Client device (e.g., at 192.168.0.101) submitting queries
- Network connectivity between devices

---

## Setup

1. **Prepare the Raspberry Pi devices:**
   - Set up SSH access on both devices
   - Build and install the ABY framework
   - Compile the policy evaluation implementation in `sfe-policy-eval/ABY/build/bin`
   - Ensure the `policy_eval_test` binary is available

2. **Configure network access:**
   - Ensure devices are accessible via SSH from the host machine
   - Verify IP addresses match those in the configuration files
   - Test SSH connections with the provided credentials

3. **Install framework dependencies:**
   - Ensure the Python testing framework is set up
   - Install required measurement modules (see main framework README)

4. **Prepare input directories:**
   - Create `files/daas/inputs/policies` directory
   - Policy files will be generated automatically by the framework's experiment modifiers

---

## Running

### Basic Time Measurements

Run the framework with the DaaS configuration:
```bash
python3 src/main.py config/daas.json
```

This will:
1. Generate random policy trees using the `DAAS.generate_policies` experiment modifier
2. Execute the secure policy evaluation on both server and client
3. Collect time measurements from both parties

---

## Configuration

The configuration file (`config/daas.json`) specifies:
- **Device connections:** SSH credentials and network addresses for each Raspberry Pi
- **Experiment modifiers:** `DAAS.generate_policies` automatically generates policy trees
- **Test parameters:**
  - `repetitions_experiment`: Number of policy evaluations per test (default: 10)
  - `max_targets`: Maximum number of targets in generated policies (default: 3)
  - `query_length`: Number of attribute-value pairs in queries (default: 5)
  - `base_dir`: Directory for storing generated policies
- **Measurements:** Time measurements for both server and client operations
- **Run commands:** ABY binary execution with role assignments (-r 0 for server, -r 1 for client)

### Policy Generation

The framework includes automatic policy generation with:
- Random operators: smax, smin, wmax, wmin, po, do, fa, wea, not
- Attribute-based targets with conditions
- XOR encryption of policy components
- Configurable policy tree depth and complexity
