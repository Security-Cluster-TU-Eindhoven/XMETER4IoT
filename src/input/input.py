class Input:
    def __init__(self, name=None, type=None, file=False, device=None):
        """
        Initialize the Input object.
        :param name: The name of the input.
        :param value: The parameter type
        :param file: Whether the input is stored in a file.
        :param device: The device associated with this input.
        """
        self.name = name
        self.type = type
        self.file = file
        self.device = device

    def generate_all_values(self):
        """
        Generate all permutations of the input.
        :return: A list of all permutations.
        """
        raise NotImplementedError("This method should be implemented by subclasses.")
    
    def get_json(self):
        """
        Get the JSON representation of the input.
        :return: A dictionary representing the input.
        """
        raise NotImplementedError("This method should be implemented by subclasses.")