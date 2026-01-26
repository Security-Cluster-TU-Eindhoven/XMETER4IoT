class ExperimentModifier:
    """
    Base class for experiment modifiers.
    
    Experiment modifiers are called after experiment generation to transform
    or enrich experiment definitions. They receive the full experiment dictionary
    and can perform any modification (e.g., syncing inputs between devices,
    adding computed parameters, modifying run commands).
    
    Subclasses should implement the modify() method to perform custom transformations.
    """
    
    def __init__(self):
        """
        Initialize the experiment modifier.
        
        Override this method in subclasses if you need to configure
        the modifier (e.g., set up external resources).
        """
        pass

    def modify(self, experiment, test_suite_name):
        """
        Modify an experiment definition.
        
        This method receives the complete experiment dictionary after generation
        and should return a (potentially modified) experiment dictionary.
        
        :param experiment: The experiment dictionary with the following structure:
            {
                "test_id": str,
                "experiment_id": int,
                "devices": [
                    {
                        "device_id": int,
                        "connection": {...},
                        "program_path": str | None,
                        "run_command": str,
                        "inputs": [{"name": str, "value": ..., "file": bool}, ...],
                        "measurements": [...]
                    },
                    ...
                ]
            }
        :param test_suite_name: The name of the test suite (config file name without extension).
                               Optional, only provided if available.
        :return: The modified experiment dictionary. Must be a valid experiment
                 configuration (validity is the user's responsibility).
        :raises NotImplementedError: If not overridden in subclass.
        """
        raise NotImplementedError("This method should be overridden by subclasses.")
