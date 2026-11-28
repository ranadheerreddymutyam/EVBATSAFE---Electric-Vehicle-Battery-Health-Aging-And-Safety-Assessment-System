"""
Centralized Engineering Calculation Layer for EV-BATSAFE.
All formulas are deterministic, physics-based, non-AI/ML conventional battery engineering methods.
Sign Convention:
  I > 0: Discharge (current leaving the battery, SOC decreases)
  I < 0: Charge (current entering the battery, SOC increases)
  I = 0: Rest / Open Circuit
"""

from .coulomb_counting import calculate_soc_step, calculate_dod
from .electrical import calculate_c_rate, calculate_electrical_power, calculate_nominal_energy
from .thermal_joule import calculate_joule_heating, calculate_temp_delta
from .health_soh import calculate_capacity_fade, calculate_capacity_soh
from .resistance import calculate_resistance_step, calculate_resistance_growth, calculate_resistance_increase
from .composite_health import calculate_composite_health_index
