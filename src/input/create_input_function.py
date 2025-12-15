from ..modules.application.example_app import GenerateMessages as example_app_generate_messages

input_functions = {
    "ExampleApp.generate_inputs": example_app_generate_messages,
}

def create_input_function(generator_name, input_path):
    """
    Create an input function instance.
    
    :param generator_name: The name of the input generator.
    :param input_path: The path where input files should be stored.
    :return: An InputFunction instance.
    """
    if generator_name not in input_functions:
        raise ValueError(f"Input function '{generator_name}' is not supported.")
    
    # Instantiate the correct subclass with the provided input_path
    input_function_instance = input_functions[generator_name](input_path)
    return input_function_instance
