
from .single_input import SingleInput
from .step_input import StepInput
from .array_input import ArrayInput
from .function_input import FunctionInput

def generate_input(input, device=None):
    """
    Generate an Input object based on the provided input dictionary.
    """
    if "value" in input:
        return SingleInput(
            input.get("name"),
            input.get("type"),
            input.get("file", False),
            device,
            input["value"])
    elif "step_value" in input:
        return StepInput(
            input.get("name"),
            input.get("type"),
            device,
            start_value=input["start_value"],
            step_value=input["step_value"],
            stop_value=input["stop_value"]
        )
    elif "values" in input:
        return ArrayInput(
            name=input.get("name"),
            type=input.get("type"),
            device=device,
            values=input["values"]
        )
    elif "generator" in input:
        return FunctionInput(
            name=input.get("name"),
            type=input.get("type"),
            device=device,
            generator=input["generator"]
        )
    else:
        raise ValueError("Unknown parameter type: " + str(input))
