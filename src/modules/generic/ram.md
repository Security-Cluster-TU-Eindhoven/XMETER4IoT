# RAM measurement
Retrieves RAM usage numbers from `/proc/<pid>/statm` and reports minimum, maximum and average usage. 
To ensure the process is running, the measurement first sleeps for 1 second.

Output is given in pages. Page size in bytes can be retrieved by `getconf PAGESIZE`.

# Prerequisites
* Connection to Unix device that writes `statm` (macOS does not).
* A program that runs for more than 1 second.

# Configuration
```json
{
    "name": "ram",
    "frequency": 1
}
```

* `frequency` at which to probe RAM consumption from `statm`, delay in seconds. If set to 0, probes only once.