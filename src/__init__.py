"""
XMeter4IoT - Measurement framework initialization.

This module ensures proper import order for decorator-based registry population.
Import order:
1. Registries (empty dicts to be populated)
2. Decorated classes (register themselves into registries)
3. Create functions (use populated registries)
"""

# Step 1: Import registries (creates empty dictionaries)
from . import registries

# Step 2: Import decorated classes (triggers decorator registration)
# Measurement classes
from .modules.generic.powertop import PowerTopMeasurement
from .modules.generic.ram import RAMMeasurement
from .modules.generic.framework_time import FrameworkTimeMeasurement

# Optional imports - may not have all dependencies installed
try:
    from .modules.generic.ppk2 import PPK2Measurement
except ImportError:
    pass

try:
    from .modules.application.example_app import MeasureTime, GenerateMessages
except ImportError:
    pass

try:
    from .modules.application.pico import MeasureClient as PicoMeasureClient, MeasureAP, MeasureServer as PicoMeasureServer, GenerateInputs
except ImportError:
    pass

try:
    from .modules.application.epptm import MeasureClient as EpptmMeasureClient, MeasureServer as EpptmMeasureServer
except ImportError:
    pass

try:
    from .modules.application.daas import MeasureClient as DaasMeasureClient, MeasureServer as DaasMeasureServer, PolicyModifier
except ImportError:
    pass

# Connection classes - may have optional dependencies
try:
    from .connect.ssh import ConnectSSH
except ImportError:
    pass

try:
    from .connect.uart import ConnectUART
except ImportError:
    pass

# Step 3: Import create functions (which use the populated registries)
from .create_measurement import create_measurement
from .create_experiment_modifier import create_experiment_modifier, apply_experiment_modifiers
from .connect.create_connection import create_connection
from .input.create_input_function import create_input_function

__all__ = [
    'registries',
    'create_measurement',
    'create_experiment_modifier',
    'apply_experiment_modifiers',
    'create_connection',
    'create_input_function',
]
