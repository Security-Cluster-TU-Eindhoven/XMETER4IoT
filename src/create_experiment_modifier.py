# Registry for experiment modifier classes.
# Add new modifiers here following the pattern: "AppName.modifier_name": ModifierClass
from .modules.application.daas import PolicyModifier as DaasPolicyModifier
from .modules.application.pico import GenerateInputs as PicoGenerateInputs


experiment_modifiers = {
    # Application-specific modifiers go here
    "DAAS.generate_policies": DaasPolicyModifier,
    "PICO.generate_inputs": PicoGenerateInputs,
}

def create_experiment_modifier(modifier_name):
    """
    Create an experiment modifier instance.
    
    :param modifier_name: The name of the experiment modifier to create.
    :return: An ExperimentModifier instance.
    :raises ValueError: If the modifier name is not registered.
    """
    if modifier_name not in experiment_modifiers:
        raise ValueError(f"Experiment modifier '{modifier_name}' is not supported. "
                        f"Available modifiers: {list(experiment_modifiers.keys())}")
    
    # Instantiate the modifier class
    modifier_instance = experiment_modifiers[modifier_name]()
    return modifier_instance


def apply_experiment_modifiers(experiment, modifier_names, test_suite_name):
    """
    Apply a sequence of experiment modifiers to an experiment.
    
    :param experiment: The experiment dictionary to modify.
    :param modifier_names: A list of modifier names to apply in order.
    :param test_suite_name: The name of the test suite (optional, passed to modifiers).
    :return: The modified experiment dictionary.
    """
    if not modifier_names:
        return experiment
    
    modified_experiment = experiment
    for modifier_name in modifier_names:
        modifier = create_experiment_modifier(modifier_name)
        modified_experiment = modifier.modify(modified_experiment, test_suite_name)
    
    return modified_experiment
