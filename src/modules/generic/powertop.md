# Powertop

Enables power usage estimations for Unix systems, using the [powertop](https://github.com/fenrus75/powertop) utility.

## Prerequisites

- Install `powertop` on the target device.
- Calibrate using `sudo powertop --calibrate`.

## Configuration

```json
{
    "name": "powertop",
    "executable_under_test": "experiment",
    "output_file": "/tmp/powertop_output.txt",
    "local_dir": "./out/powertop/"
}
```