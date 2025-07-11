# Testing application

This folder contains an simple Docker application to test the basic functionality of the framework. By replacing any hardware by Docker containers, the framework can be tested reliably without possible connection issues.

> **Note:** This test relies on the host machine to have access to the containers. In macOS the host does not have this access, so this test should be performed on Linux.

## Application description


## Running
1. Build the containers
   ```bash
   docker compose build
   ```
1. Create the network
   ```bash
   docker network create --driver=bridge mynet
   ```
1. Run the framework using the `test.json` configuration.