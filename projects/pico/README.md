# PICO

We distinguish 2 types of PICO tests. The difference is their thoroughness (and duration).
1. The tests in which we use PICO to show the ability of this framework. In between executing these test suites, a manual reconfiguration is required. See [framework demo instructions](#Instructions-framework-demo) for step-by-step instructions.
   - `config/pico_example_time.json` runs through various features of the framework while testing PICO: At various depths, the client tests 3 disclosure strategies (by_risk, by_layer and immediate). It records internal measurements (e.g., time, number of iterations).
   - `config/pico_example_power.json` runs through various features of the framework while testing PICO: At various depths, the client tests 3 disclosure strategies (by_risk, by_layer and immediate). It performs power measurements using the PPK2.
1. The tests in which we use this framework to test PICO itself. In between executing these test files, a manual reconfiguration is required. See [PICO testing instructions](#Instructions-PICO-testing) for step-by-step instructions.
   - TODO

---

## General setup

1. Connect one Zolertia to your (Linux) PC.
   - Change into the client repository, specifically `examples/rpl-border-router`.
   - Upload the border router software:
     ```bash
     sudo make PORT=/dev/ttyUSB0 TARGET=zoul BOARD=remote-revb border-router.upload
     ```
   - Connect the border router:
     ```bash
     sudo make PORT=/dev/ttyUSB0 TARGET=zoul connect-router
     ```
   - Leave this running throughout.
1. Set up the attribute provider and server
   - Create the docker networks to connect to the border router:
     ```bash
     docker network create --driver=bridge --ipv6 --subnet=2001:db8:abc:1234::/64 br0
     docker network create --driver=bridge --ipv6 --subnet=2002:db8:abc:1234::/64 br2
     ```
   - Change into the server repository
   - Build the docker images
     ```bash
     docker image build -f Dockerfile-server -t pico-server .
     docker image build -f Dockerfile-AP -t pico-ap .
     ```
1. Modify your local aiocoap library. See [this README.md section](server/README.md#modify-aiocoap-library).

---

## Instructions framework demo

These instructions were designed for running the attribute provider and server on Linux in Docker and running the client and border router on Zolertia RE-motes.

1. Follow the [general setup](#general-setup).
1. Connect the second Zolertia to your PC.
1. Upload the client software to the second Zolertia:
   ```bash
   sudo make PORT=/dev/ttyUSB1 TARGET=zoul BOARD=remote-revb coap-example-client.upload
   ```
1. Start the Docker containers
   ```bash
   docker run -p 5684:5683/udp -p 1022:22 --network br0 -it -v ./files/client/:/usr/app/files/client -v ./files/attribute_provider/:/usr/app/files/attribute_provider -v ./files/graphs/:/usr/app/graphs pico-ap
   docker run -p 5683:5683/udp -p 2022:22 --network br2 -it -v ~/.local/lib/python3.8/site-packages/aiocoap:/usr/local/lib/python3.10/site-packages/aiocoap -v ./files/server/:/usr/app/files/server -v ./files/graphs/:/usr/app/graphs pico-server
   ```
1. Run the framework with `config/pico_example_time.json`.
   - **Input files (tree, policy, settings) are automatically generated** by the `PICO.generate_inputs` ExperimentModifier based on the `depth`, `nr_of_attributes`, and `idx` parameters specified in the config file.
   - Files are generated on-the-fly for each experiment and stored in `files/pico_depth_attr_test/inputs/exp_<experiment_id>/dev_1/` and `dev_2/` directories.
1. For power measurements:
   - Upload `coap-example-client` from the `projects/pico/energy` onto the Zolertia client.
   - Disconnect the second Zolertia, and connect it via the PPK2 to your PC (in power supply mode).
     - PPK2 `VOUT` to Zolertia `BAT`
     - PPK2 `GND` to Zolertia `GND`
   - Then, also connect the logic ports.
     - PPK2 `VCC` to Zolertia `+3.3V`
     - PPK2 `GND` to Zolertia `GND`
     - PPK2 `D0` to Zolertia `GPD0`
     - PPK2 `D1` to Zolertia `GPC2`
     - PPK2 `D2` to Zolertia `GPC3`
     - PPK2 `D3` through `D7` to Zolertia `GND`
   - Run the framework with `config/pico_example_energy.json`. __Note that power measurements are significantly slower than time measurements.__

---

## Instructions PICO testing
Follow the steps laid out above in the framework demo.

1. When running the timing measurements, use the `pico_time.json` config instead.
2. Set `RISK_FACTOR` to `1/(2**depth)` in `server/src/server/config.py` and rebuild the Docker image for the server.
3. Run the `pico_risk.json` test suite to obtain risk measurments with only accept cases.
4. After, follow the steps to upload the energy measurement client and connect the PPK2.
5. Restore the `RISK_FACTOR` to `1.0` in `server/src/server/config.py` and rebuild the Docker image for the server.
6. Run `pico_energy.json` to generate the experiments and set up the directory structure. If you want to run the power measurments on the same inputs as the timing measurements, kill the program after generating the inputs, and copy `files/pico_time/inputs/` to `files/pico_energy/inputs/`.
7. Run `pico_energy.json` again without generating a new experiment file. 
