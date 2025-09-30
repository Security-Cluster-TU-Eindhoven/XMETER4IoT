# Framework Time

Measures the execution time of program from the framework's point of view.

**Note:** We strongly discourage using these measurements for reporting results. The framework cannot make any guarantees on overhead or reproducibility of measurements. It is guaranteed to overestimate the execution time.
Instead, this can be used as a rough estimate of experiment execution time. This may be useful when requiring a time estimate for the duration of other tests (e.g., powertop).

## Configuration

```json
{
    "name": "framework_time",
}
```