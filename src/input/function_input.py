from .input import Input
from .single_input import SingleInput

from modules.application.example_app import generate_messages as example_app_generate_messages

input_functions = {
    "ExampleApp.generate_inputs": example_app_generate_messages,
}
class FunctionInput(Input):
    def __init__(self, name, type, file, input_path, device, generator, *args, **kwargs):
        super().__init__(name, type, file, device, *args, **kwargs)
        self.generator_name = generator
        self.input_path = input_path

    def generate_all_values(self):
        print(f"Generating inputs for {self.name} using {self.generator_name}()")
        values = input_functions.get(self.generator_name)(self.input_path)

        permutations = []
        for value in values:
            permutations.append(SingleInput(
                value=value,
                file=self.file,
                device=self.device,
                name=self.name,
                type=self.type
            ))
        
        return permutations
    
    def __str__(self):
        return f"<{self.name} | {self.generator_name}()>"
    
    def __repr__(self):
        return f"<{self.name} | {self.generator_name}()>"