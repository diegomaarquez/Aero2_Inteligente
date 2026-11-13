"""Parametros fisicos del Quanser Aero 2 (configuracion 2-DOF helicoptero).

Los valores por defecto son valores TIPICOS del Aero de Quanser, usados solo como
respaldo. Para usar TUS parametros exactos (aero2_parameters.m / aero2_parameters_id.m)
ejecuta en MATLAB:  matlab/export_params_for_python.m  -> genera aero2_params.json
y el entorno lo cargara automaticamente.
"""
import json, os
from dataclasses import dataclass, asdict, field


@dataclass
class Aero2Params:
    # --- Planta (identica a la del Simulink) ---
    # theta'' = (Dt*Kpp*Vp + Dt*Kpy*Vy*c - Dp*theta' - Ksp*theta)/Jp
    # psi''   = (Dt*Kyy*Vy + Dt*Kyp*Vp*c - Dy*psi')/Jy      (c = acople on/off)
    Jp: float = 0.0219
    Jy: float = 0.0220
    Dp: float = 0.0071
    Dy: float = 0.0220
    Ksp: float = 0.0375
    Kpp: float = 0.0011
    Kpy: float = 0.0021
    Kyp: float = -0.0027
    Kyy: float = 0.0022
    Dt: float = 1.0
    coupling: bool = False      # Manual Switch del Simulink (por defecto: desacoplado)
    # --- Elementos del lazo de RL ---
    Ts: float = 0.002           # tiempo de muestreo [s]
    tau_filt: float = 0.02      # derivada filtrada s/(0.02 s + 1)
    v_max: float = 24.0         # saturacion de voltaje [V]
    integrator_gain: float = 1.0  # Discrete-Time Integrator: V[k+1] = V[k] + gain*Ts*a[k]
    theta_lim: float = 0.7853981633974483   # 45 deg
    psi_lim: float = 2.6179938779914944     # +/-150 deg = 300 deg de recorrido total (configurable)
    delta_v_levels: tuple = (-1.5, 0.0, 1.5)

    @staticmethod
    def load(path=None):
        p = Aero2Params()
        path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "aero2_params.json")
        if os.path.exists(path):
            with open(path) as f:
                d = json.load(f)
            for k, v in d.items():
                if hasattr(p, k):
                    setattr(p, k, tuple(v) if isinstance(v, list) else v)
            print(f"[params] cargados desde {path}")
        else:
            print("[params] aero2_params.json no encontrado: usando valores tipicos del Aero (ver README)")
        return p

    def as_dict(self):
        return asdict(self)
