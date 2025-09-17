# Powertop

Enables power usage estimations for Unix systems, using the [powertop](https://github.com/fenrus75/powertop) utility.

## Prerequisites

- Install `powertop` on the target device.
- Calibrate using `sudo powertop --calibrate`.

## Configuration

```json
{
    "name": "powertop",
    "duration": 30
}
```

**NOTE:** Choosing the right `duration` is critical. A duration that is too short will not record the entire program. On the other hand, each experiment will need to wait for the powertop time to expire before continuing.