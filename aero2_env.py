"""Entorno Gymnasium del Quanser Aero 2 (2-DOF: pitch + yaw).

Replica el modelo Simulink 'aero2_rl_env':
  * accion discreta (9 combinaciones de incrementos de voltaje [dVp, dVy])
  * Discrete-Time Integrator (Euler adelante, gain 1, Ts) con limite +-24 V
  * planta linealizada (funciones de transferencia pitch / yaw) discretizada con ZOH exacto
  * derivada filtrada s/(0.02 s+1) para theta_dot y psi_dot
  * observacion [theta, psi, theta_dot, psi_dot], reward_calc y terminacion por limites
Opcional: model='nonlinear' (gravedad con sin(theta) + topes mecanicos en el render).
"""
import numpy as np
import gymnasium as gym
from gymnasium import spaces
from scipy.linalg import expm
from aero2_params import Aero2Params


def build_action_set(levels):
    """Misma construccion que ndgrid(...) en MATLAB: dVp varia mas rapido. Devuelve (9,2)."""
    lv = np.asarray(levels, dtype=float)
    dvp, dvy = np.meshgrid(lv, lv, indexing="ij")
    return np.stack([dvp.ravel(order="F"), dvy.ravel(order="F")], axis=1)


class Aero2Env(gym.Env):
    metadata = {"render_modes": ["human", "rgb_array"], "render_fps": 60}

    def __init__(self, params: Aero2Params = None, model="linear", max_steps=2500,
                 init_deg=(0.0, 0.0), action_set=None, render_mode=None, action_repeat=1, obs_voltage=False):
        super().__init__()
        self.p = params or Aero2Params.load()
        self.model = model
        self.obs_voltage = bool(obs_voltage)       # True: observacion = [theta, psi, dtheta, dpsi, Vp/24, Vy/24]
        self.action_repeat = int(action_repeat)   # cada decision se mantiene N pasos de Ts (1 = como el Simulink)
        self.max_steps = max_steps
        self.init_deg = init_deg      # (+-theta0, +-psi0) aleatorio en cada reset; (0,0) = como Simulink
        self.action_set = np.asarray(action_set, float) if action_set is not None else build_action_set(self.p.delta_v_levels)
        self.action_space = spaces.Discrete(len(self.action_set))
        self.observation_space = spaces.Box(-np.inf, np.inf, shape=(6 if self.obs_voltage else 4,), dtype=np.float32)
        self.render_mode = render_mode
        self._build_discrete_model()
        self.reset_state()

    # ------------------------------------------------------------------ fisica
    def _build_discrete_model(self):
        p = self.p
        c = 1.0 if p.coupling else 0.0
        # x = [theta, dtheta, psi, dpsi, f_theta, f_psi]  (f_* = estados del filtro de derivada)
        A = np.zeros((6, 6)); B = np.zeros((6, 2))
        A[0, 1] = 1; A[1, 0] = -p.Ksp / p.Jp; A[1, 1] = -p.Dp / p.Jp
        A[2, 3] = 1; A[3, 3] = -p.Dy / p.Jy
        B[1, 0] = p.Dt * p.Kpp / p.Jp; B[1, 1] = c * p.Dt * p.Kpy / p.Jp
        B[3, 0] = c * p.Dt * p.Kyp / p.Jy; B[3, 1] = p.Dt * p.Kyy / p.Jy
        A[4, 0] = 1 / p.tau_filt; A[4, 4] = -1 / p.tau_filt
        A[5, 2] = 1 / p.tau_filt; A[5, 5] = -1 / p.tau_filt
        self.A, self.B = A, B
        # discretizacion ZOH exacta
        M = np.zeros((8, 8)); M[:6, :6] = A * p.Ts; M[:6, 6:] = B * p.Ts
        E = expm(M)
        self.Ad, self.Bd = E[:6, :6], E[:6, 6:]

    def _f_nl(self, x, v):
        p = self.p; c = 1.0 if p.coupling else 0.0
        th, dth, ps, dps = x[0], x[1], x[2], x[3]
        ddth = (p.Dt * (p.Kpp * v[0] + c * p.Kpy * v[1]) - p.Dp * dth - p.Ksp * np.sin(th)) / p.Jp
        ddps = (p.Dt * (p.Kyy * v[1] + c * p.Kyp * v[0]) - p.Dy * dps) / p.Jy
        return np.array([dth, ddth, dps, ddps, (th - x[4]) / p.tau_filt, (ps - x[5]) / p.tau_filt])

    def _propagate(self, x, v):
        if self.model == "linear":
            return self.Ad @ x + self.Bd @ v
        h = self.p.Ts; k1 = self._f_nl(x, v); k2 = self._f_nl(x + h / 2 * k1, v)
        k3 = self._f_nl(x + h / 2 * k2, v); k4 = self._f_nl(x + h * k3, v)
        return x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)

    # ------------------------------------------------------------------ RL API
    def reset_state(self, theta0=0.0, psi0=0.0):
        self.x = np.array([theta0, 0.0, psi0, 0.0, theta0, psi0])
        self.v = np.zeros(2)          # salida de los integradores (Vp, Vy)
        self.t_steps = 0
        self.last_reward = 0.0
        self.recovery_until = 0

    def obs(self):
        x, p = self.x, self.p
        o = [x[0], x[2], (x[0] - x[4]) / p.tau_filt, (x[2] - x[5]) / p.tau_filt]
        if self.obs_voltage:
            o += [self.v[0] / p.v_max, self.v[1] / p.v_max]
        return np.array(o, dtype=np.float32)

    def reward(self, terminated_hit):
        th, ps, dth, dps = self.obs().astype(float)[:4]
        if terminated_hit:
            return -500.0
        return -(2.0 * (th ** 2 + ps ** 2) + 0.1 * (dth ** 2 + dps ** 2) + 0.001 * (self.v[0] ** 2 + self.v[1] ** 2))

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        o = options or {}
        if "theta0" in o or "psi0" in o:
            th0, ps0 = o.get("theta0", 0.0), o.get("psi0", 0.0)
        else:
            r = np.deg2rad(self.init_deg)
            th0, ps0 = self.np_random.uniform(-1, 1) * r[0], self.np_random.uniform(-1, 1) * r[1]
        self.reset_state(th0, ps0)
        return self.obs(), {}

    def kick(self, dtheta=0.0, dpsi=0.0):
        """Perturbacion externa (golpe) sobre las velocidades angulares."""
        self.x[1] += np.clip(dtheta, -0.25, 0.25); self.x[3] += np.clip(dpsi, -0.35, 0.35)
        self.recovery_until = max(self.recovery_until, self.t_steps + int(8.0 / self.p.Ts))

    def step(self, action):
        total = 0.0
        for _ in range(self.action_repeat):
            obs, r, term, trunc, info = self._step1(action)
            total += r
            if term or trunc:
                break
        return obs, total, term, trunc, info

    def _step1(self, action):
        p = self.p
        dv = self.action_set[int(action)]
        self.x = self._propagate(self.x, self.v)                     # planta usa V[k] (salida del integrador)
        self.v = np.clip(self.v + p.integrator_gain * p.Ts * dv, -p.v_max, p.v_max)   # integrador -> V[k+1]
        self.t_steps += 1
        hit = abs(self.x[0]) > p.theta_lim or abs(self.x[2]) > p.psi_lim
        # Durante la recuperación no terminar por un pico transitorio: modelar topes amortiguados.
        if hit and self.t_steps < self.recovery_until:
            for angle, velocity, limit in ((0, 1, p.theta_lim), (2, 3, p.psi_lim)):
                if abs(self.x[angle]) > limit:
                    self.x[angle] = np.sign(self.x[angle]) * limit
                    if np.sign(self.x[velocity]) == np.sign(self.x[angle]):
                        self.x[velocity] *= -0.15
            hit = False
        r = self.reward(hit)
        self.last_reward = r
        truncated = self.t_steps >= max(self.max_steps, self.recovery_until)
        info = {"Vp": self.v[0], "Vy": self.v[1], "t": self.t_steps * p.Ts}
        return self.obs(), r, bool(hit), bool(truncated), info
