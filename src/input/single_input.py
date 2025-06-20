from .input import Input

class SingleInput(Input):
    def __init__(self, name, type, device, value, *args, **kwargs):
        super().__init__(name, type, device, *args, **kwargs)
        self.value = value

    def generate_all_values(self):
        """
        Generate all permutations of the input.
        :return: A list containing a single permutation with the value.
        """
        return [self]
    
    def get_json(self):
        return {
            "name": self.name,
            "value": self.value
        }
    
    def __str__(self):
        return f"<{self.name} | {self.value}>"
    
    def __repr__(self):
        return f"<{self.name} | {self.value}>"