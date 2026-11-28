# EV-BATSAFE — Assumptions, Boundary Limitations & Unsupported Parameters

## 1. Physics & Model Assumptions
1. **Lumped Thermal Model**: Thermal response assumes single-state lumped core dynamics with convection dissipation to ambient air.
2. **1D Coulomb Counting**: SOC estimation assumes constant average coulombic efficiency. Periodic OCV calibration is recommended to avoid integration drift.
3. **Load-Step Impedance**: Internal resistance estimation requires discrete current step transitions with $|\Delta I| \ge 0.5\text{ A}$.

## 2. Unsupported Parameters (Explicitly Omitted / Badged)
In strict accordance with scientific honesty:
- **No Remaining Useful Life (RUL)**: Accurate RUL requires extensive cycle-to-failure empirical cell testing under varied profiles.
- **No Individual Cell-Level Values**: System operates on pack-level measurements. Cell-level distribution is rendered as *"Not available in current pack-level dataset"*.
- **No State of Energy (SOE) / State of Power (SOP)**: Requires detailed dynamic diffusion and polarization impedance matrices.
- **No SEI Layer Thickness / Lithium Plating Quantifications**: Microscale electrochemical mechanisms are not fabricated from macro pack data.
- **No Arbitrary Numeric Safety Scores**: Safety is evaluated via deterministic threshold violations, not arbitrary black-box scores.
