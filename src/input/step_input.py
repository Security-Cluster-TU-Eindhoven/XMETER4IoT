from .input import Input
from .single_input import SingleInput

class StepInput(Input):
    def __init__(self, name, type, file, device, start_value, step_value, stop_value, *args, **kwargs):
        super().__init__(name, type, file, device, *args, **kwargs)
        self.start_value = start_value
        self.step_value = step_value
        self.stop_value = stop_value

    def generate_all_values(self):
        """
        Generate all permutations of the step input.
        :return: A list of values from start_value to stop_value, incremented by step_value.
        """
        if self.step_value <= 0:
            return []
        
        permutations = []
        current_value = self.start_value
        while (self.step_value > 0 and current_value <= self.stop_value) or (self.step_value < 0 and current_value >= self.stop_value):
            permutations.append(SingleInput(
                value=current_value,
                file=self.file,
                device=self.device,
                name=self.name,
                type=self.type
            ))
            current_value += self.step_value
        
        return permutations
    
    def __str__(self):
        return f"<{self.name} | {self.start_value}, {self.step_value}, {self.stop_value}>"
    
    def __repr__(self):
        return f"<{self.name} | {self.start_value}, {self.step_value}, {self.stop_value}>"