
from .single_input import SingleInput
from .step_input import StepInput
from .array_input import ArrayInput
from .function_input import FunctionInput

def generate_input(input, device, input_path):
    """
    Generate an Input object based on the provided input dictionary.
    """
    if "value" in input:
        return SingleInput(
            input["name"],
            input["type"],
            input.get("file", False),
            device,
            input["value"])
    elif "step_value" in input:
        return StepInput(
            input["name"],
            input["type"],
            False, # Steps can't be strings, so can't point to a file
            device,
            input["start_value"],
            input["step_value"],
            input["stop_value"]
        )
    elif "values" in input:
        return ArrayInput(
            input["name"],
            input["type"],
            input.get("file", False),
            device,
            input["values"]
        )
    elif "generator" in input:
        return FunctionInput(
            input["name"],
            input["type"],
            input.get("file", False),
            input_path, # Make suggestion where to generate input files, even though we can handle any path
            device,
            input["generator"]
        )
    else:
        raise ValueError("Unknown parameter type: " + str(input))
