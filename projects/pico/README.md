# PICO

We distinguish 2 types of PICO tests:
1. The tests in which we use PICO to show the ability of this framework. In between executing these test files, a manual reconfiguration is required. See [framework demo instructions](#Instructions-framework-demo) for step-by-step inst.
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
     sudo make PORT=/dev/ttyUSB0 TARGET=zoul BOARD=remote-revb  rpl-border-router.upload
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
1. Generate the input files manually
   ```bash
   python3 projects/pico/server/prepare/Master_gen.py -a 3 -d 3 -n 5 -o files/pico_example_time/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 3 -d 4 -n 5 -o files/pico_example_time/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 3 -d 5 -n 5 -o files/pico_example_time/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 4 -d 3 -n 5 -o files/pico_example_time/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 4 -d 4 -n 5 -o files/pico_example_time/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 4 -d 5 -n 5 -o files/pico_example_time/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 5 -d 3 -n 5 -o files/pico_example_time/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 5 -d 4 -n 5 -o files/pico_example_time/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 5 -d 5 -n 5 -o files/pico_example_time/inputs/depth_attr_test/

   python3 projects/pico/server/prepare/Master_gen.py -a 3 -d 3 -n 5 -o files/pico_example_power/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 3 -d 4 -n 5 -o files/pico_example_power/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 3 -d 5 -n 5 -o files/pico_example_power/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 4 -d 3 -n 5 -o files/pico_example_power/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 4 -d 4 -n 5 -o files/pico_example_power/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 4 -d 5 -n 5 -o files/pico_example_power/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 5 -d 3 -n 5 -o files/pico_example_power/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 5 -d 4 -n 5 -o files/pico_example_power/inputs/depth_attr_test/
   python3 projects/pico/server/prepare/Master_gen.py -a 5 -d 5 -n 5 -o files/pico_example_power/inputs/depth_attr_test/
   ```

---

## Instructions framework demo

These instructions were designed for running the attribute provider and server on Linux in Docker and running the client and border router on Zolertia RE-motes.

1. Follow the [general setup](#general-setup).
1. Connect the second Zolertia to your PC.
1. Upload the client software to the second Zolertia:
   ```bash
   sudo make PORT=/dev/ttyUSB1 TARGET=zoul BOARD=remote-revb coap-example-client.upload
   ```
1. Generate the attributes, attribute values, and policies. **TODO**
1. Start the Docker containers
   ```bash
   docker run -p 5684:5683/udp -p 1022:22 --network br0 -it -v ./files/client/:/usr/app/files/client -v ./files/attribute_provider/:/usr/app/files/attribute_provider -v ./files/graphs/:/usr/app/graphs pico-ap
   docker run -p 5683:5683/udp -p 2022:22 --network br2 -it -v ~/.local/lib/python3.8/site-packages/aiocoap:/usr/local/lib/python3.10/site-packages/aiocoap -v ./files/server/:/usr/app/files/server -v ./files/graphs/:/usr/app/graphs pico-server
   ```
1. Run the framework with `config/pico_example_time.json`.
1. Disconnect the second Zolertia, and connect it via the PPK2 to your PC (in power supply mode).
1. Run the framework with `config/pico_example_power.json`.

---

## Instructions PICO testing
TODO