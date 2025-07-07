from .input import Input
from .single_input import SingleInput

class ArrayInput(Input):
    def __init__(self, name, type, file, device, values, *args, **kwargs):
        super().__init__(name, type, file, device, *args, **kwargs)
        self.values = values

    def generate_all_values(self):
        permutations = []
        for value in self.values:
            permutations.append(SingleInput(
                    value=value,
                    file=self.file,
                    device=self.device,
                    name=self.name,
                    type=self.type
                ))
        return permutations
    
    def __str__(self):
        return f"<{self.name} | {self.values}>"
    
    def __repr__(self):
        return f"<{self.name} | {self.values}>"