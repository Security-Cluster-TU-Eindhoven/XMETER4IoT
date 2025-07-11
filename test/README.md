# Testing application

This folder contains an simple Docker application to test the basic functionality of the framework. By replacing any hardware by Docker containers, the framework can be tested reliably without possible connection issues.

> **Note:** This test relies on the host machine to have access to the containers. In macOS the host does not have this access, so this test should be performed on Linux. Windows is untested.

## Application description
The application consists of a server and client. The server hosts a web server that will compute the HMAC with a given key (config: key) and message (config: message). The client recursively (config: depth) sends packets to the server to have the HMAC computed. It starts by sending message, but continues using subsequent HMAC results.

## Running
1. Build the containers
   ```bash
   docker compose build
   ```
1. Create the network
   ```bash
   docker network create --driver=bridge mynet
   ```
1. Start the containers
   ```bash
   docker compose up -d
   ```
1. Run the framework using the `example.json` configuration.