# Powertop

Enables power usage estimations for Unix systems, using the [powertop](https://github.com/fenrus75/powertop) utility.

## Prerequisites

- Install `powertop` on the target device.
- Calibrate using `sudo powertop --calibrate`.

## Configuration

```json
{
    "name": "powertop",
    "duration": 30,
    "duration_path": "files/example/measurements/powertop_time_test/"
}
```

- Config 1 (**Static duration**): Only set the `duration` parameter to a number of seconds. **Note:** Choosing the right `duration` is critical. A duration that is too short will not record the entire program. On the other hand, each experiment will need to wait for the powertop time to expire before continuing.
- Config 2 (**Measurement**): Measure the execution time in advance (e.g., using framework_time) and specify the path (`duration_path`) where these results are stored. Note that powertop will automatically append the right subdirectory based on experiment and device (e.g., set `duration_path` to `/home/user/iot-testing-framework/files/example/measurements/powertop_time_test/` and `1/dev_1/framework_time.out` will be appended).
- Config 3 (**Measurement + offset**): Set both `duration_path` and `duration` to apply a static offset specified in `duration` to the measurement in `duration_path`. When `duration` is set to 0, config 3 is equal to config 2.