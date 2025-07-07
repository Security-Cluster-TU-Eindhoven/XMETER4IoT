from .input import Input
from .single_input import SingleInput

class FunctionInput(Input):
    def __init__(self, name, type, file, input_path, device, generator, *args, **kwargs):
        super().__init__(name, type, file, input_path, device, *args, **kwargs)
        self.generator_name = generator

    def generate_all_values(self):
        # TODO: Mapping between generator names and actual generator functions
        # Produce inputs in the directory input_path
        values = []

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