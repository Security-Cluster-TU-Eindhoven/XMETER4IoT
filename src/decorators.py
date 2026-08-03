"""Decorators for registering measurement, connection, input function, and experiment modifier classes."""

from typing import Callable, Type
from . import registries


def register_measurement(key: str) -> Callable[[Type], Type]:
    """
    Decorator to register a measurement class in the measurements registry.
    
    Usage:
        @register_measurement("AppName.measurement_type")
        class MeasureTime:
            ...
    """
    def wrapper(cls: Type) -> Type:
        registries.measurements[key] = cls
        return cls
    return wrapper


def register_connection(key: str) -> Callable[[Type], Type]:
    """
    Decorator to register a connection class in the connection_types registry.
    
    Usage:
        @register_connection("ssh")
        class ConnectSSH:
            ...
    """
    def wrapper(cls: Type) -> Type:
        registries.connection_types[key] = cls
        return cls
    return wrapper


def register_input_function(key: str) -> Callable[[Type], Type]:
    """
    Decorator to register an input function class in the input_functions registry.
    
    Usage:
        @register_input_function("AppName.generate_inputs")
        class GenerateMessages:
            ...
    """
    def wrapper(cls: Type) -> Type:
        registries.input_functions[key] = cls
        return cls
    return wrapper


def register_experiment_modifier(key: str) -> Callable[[Type], Type]:
    """
    Decorator to register an experiment modifier class in the experiment_modifiers registry.
    
    Usage:
        @register_experiment_modifier("AppName.modifier_type")
        class PolicyModifier:
            ...
    """
    def wrapper(cls: Type) -> Type:
        registries.experiment_modifiers[key] = cls
        return cls
    return wrapper
