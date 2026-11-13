"""Politica DQN exportada desde MATLAB, evaluada solo con NumPy (no requiere torch ni MATLAB)."""
import json, os, time, glob
import numpy as np


class MLPPolicy:
    def __init__(self, layers, action_set=None, meta=None):
        self.layers = layers          # lista de dicts: {'type':'fc','W':(out,in),'b':(out,)} | {'type':'relu'|'tanh'}
        self.action_set = None if action_set is None else np.asarray(action_set, float)
        self.meta = meta or {}

    @staticmethod
    def from_json(path):
        with open(path) as f:
            d = json.load(f)
        layers = []
        for L in d["layers"]:
            if L["type"] == "fc":
                b = np.asarray(L["b"], float).ravel()
                W = np.asarray(L["W"], float).reshape(b.size, -1)
                layers.append({"type": "fc", "W": W, "b": b})
            else:
                layers.append({"type": L["type"]})
        a = d.get("action_set")
        if a is not None:
            a = np.asarray(a, float)
            if a.shape[0] == 2 and a.ndim == 2:   # MATLAB 2xN -> Nx2
                a = a.T
        return MLPPolicy(layers, a, d.get("meta", {}))

    def q_values(self, obs):
        h = np.asarray(obs, float).ravel()
        for L in self.layers:
            if L["type"] == "fc":
                h = L["W"] @ h + L["b"]
            elif L["type"] == "relu":
                h = np.maximum(h, 0)
            elif L["type"] == "tanh":
                h = np.tanh(h)
            else:
                raise ValueError(L["type"])
        return h

    def act(self, obs):
        return int(np.argmax(self.q_values(obs)))


class LivePolicyFile:
    """Vigila el JSON que escribe MATLAB durante el entrenamiento y recarga los pesos al cambiar."""

    def __init__(self, path):
        self.path = path; self._mtime = 0; self.policy = None; self.reloads = 0

    def poll(self):
        # También lee los snapshots alternativos publicados si Windows bloqueó el JSON fijo.
        candidates = [self.path] + glob.glob(self.path + ".snapshot-*.json")
        existing = []
        for path in candidates:
            try:
                st = os.stat(path)
                existing.append((st.st_mtime_ns, path))
            except OSError:
                continue
        if not existing:
            return False
        m, path = max(existing)
        key = (m, path)
        if key == self._mtime:
            return False
        try:
            new_policy = MLPPolicy.from_json(path)
            self.policy = new_policy
            self._mtime = key
            self.reloads += 1
            return True
        except (OSError, ValueError, KeyError, json.JSONDecodeError):
            # Mantener la última red válida, sin interrumpir la simulación.
            return False

    @property
    def meta(self):
        return self.policy.meta if self.policy else {}
