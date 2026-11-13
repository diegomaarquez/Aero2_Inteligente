"""Servidor del Aero 2: simula en Python (env + politica) y transmite el estado al navegador (three.js).
    python aero2_server.py --mode policy --policy agent_policy.json
    python aero2_server.py --train                  # entrena en Python y lo ves en vivo
    python aero2_server.py --mode live       # vigila live_policy.json (entrenamiento externo, p.ej. MATLAB)
Abre http://localhost:8000
"""
import argparse, json, os, subprocess, sys, threading, time, webbrowser, glob
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import numpy as np

from aero2_params import Aero2Params
from aero2_env import Aero2Env
from aero2_policy import MLPPolicy, LivePolicyFile

WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")
MODES = ["policy", "live", "zero", "random", "manual"]
MIME = {".html": "text/html; charset=utf-8", ".js": "application/javascript", ".css": "text/css", ".json": "application/json"}


class Sim:
    def __init__(self, a):
        self.a = a
        self.p = Aero2Params.load(a.params)
        self.env = Aero2Env(self.p, model=a.model, max_steps=int(a.episode_seconds / self.p.Ts), init_deg=tuple(a.init_deg))
        self.lock = threading.Lock()
        self.mode = a.mode; self.speed = a.speed; self.paused = False; self.eps = a.epsilon
        self.rng = np.random.default_rng(a.seed)
        self.policy = None; self.live = None; self.reloads = 0; self.meta = {}
        self.manual = np.zeros(2)
        self.train_done = False; self.train_exit = None; self.train_proc = None; self.train_message = ""
        self.ep = 0; self.ep_ret = 0.0; self.last_ret = None; self.status = ""; self.end_wall = None
        self.snap = {}
        self._init_policy()
        self.obs, _ = self.env.reset(seed=a.seed)
        self._publish()

    # -------------------------------------------------- politica
    def _apply_meta(self, pol):
        m = pol.meta or {}
        self.meta = m
        e = self.env
        e.action_repeat = int(m.get("action_repeat", 1))
        e.p.integrator_gain = float(m.get("integrator_gain", 1.0))
        e.obs_voltage = bool(m.get("obs_voltage", False))
        if pol.action_set is not None and len(pol.action_set) == len(e.action_set):
            e.action_set = pol.action_set
        self.obs = e.obs()          # la dimension de la observacion pudo cambiar (con/sin voltajes)

    def _init_policy(self):
        a = self.a
        if a.mode == "live" or a.train:
            self.mode = "live"; self.live = LivePolicyFile(a.live_file)
        elif os.path.exists(a.policy):
            self.policy = MLPPolicy.from_json(a.policy); self._apply_meta(self.policy)
            print("[policy] cargada", a.policy, self.meta)
        elif a.mode == "policy":
            print("[policy] AVISO: %s no existe; arranco en modo 'zero'." % a.policy); self.mode = "zero"

    def current_policy(self):
        if self.live is not None:
            if self.live.poll():
                self.reloads = self.live.reloads; self._apply_meta(self.live.policy)
            return self.live.policy
        return self.policy

    def choose(self):
        e = self.env; n = len(e.action_set)
        zero = int(np.argmin(np.abs(e.action_set).sum(1)))
        if self.mode == "zero": return zero
        if self.mode == "random": return int(self.rng.integers(n))
        if self.mode == "manual": return int(np.argmin(np.linalg.norm(e.action_set - self.manual, axis=1)))
        pol = self.current_policy()
        if pol is None: return zero
        if self.eps > 0 and self.rng.random() < self.eps: return int(self.rng.integers(n))
        return pol.act(self.obs)

    # -------------------------------------------------- bucle
    def reset_ep(self):
        self.last_ret = self.ep_ret; self.ep += 1; self.ep_ret = 0.0
        self.obs, _ = self.env.reset(); self.status = ""; self.end_wall = None

    def command(self, c):
        with self.lock:
            k = c.get("cmd")
            if k == "pause": self.paused = not self.paused
            elif k == "reset": self.reset_ep()
            elif k == "kick":
                self.env.kick(float(c.get("dth", 0)), float(c.get("dps", 0)))
                self.end_wall = None
                self.status = "RECUPERACIÓN: 8 s adicionales"
            elif k == "mode" and c.get("mode") in MODES:
                self.mode = c["mode"]
                if self.mode == "live" and self.live is None: self.live = LivePolicyFile(self.a.live_file)
                if self.mode == "policy" and self.policy is None and os.path.exists(self.a.policy):
                    self.policy = MLPPolicy.from_json(self.a.policy); self._apply_meta(self.policy)
            elif k == "speed": self.speed = float(np.clip(float(c.get("v", 1)), 0.05, 40))
            elif k == "eps": self.eps = float(np.clip(float(c.get("v", 0)), 0, 1))
            elif k == "manual":
                if "dvp" in c: self.manual[0] = float(c["dvp"])
                if "dvy" in c: self.manual[1] = float(c["dvy"])

    def _publish(self):
        e, p = self.env, self.p
        self.snap = {"t": round(e.t_steps * p.Ts, 4), "th": float(e.x[0]), "ps": float(e.x[2]), "dth": float(e.x[1]), "dps": float(e.x[3]),
                     "vp": float(e.v[0]), "vy": float(e.v[1]), "ret": round(self.ep_ret, 2), "last": self.last_ret, "ep": self.ep,
                     "status": self.status, "mode": self.mode, "speed": self.speed, "eps": self.eps, "paused": self.paused,
                     "reloads": self.reloads, "meta": self.meta, "manual": self.manual.tolist(), "model": self.a.model,
                     "lim": [p.theta_lim, p.psi_lim], "vmax": p.v_max, "have_policy": bool((self.live and self.live.policy) or self.policy),
                     "train_done": self.train_done, "train_exit": self.train_exit, "train_message": self.train_message,
                     "recovery_seconds": round(max(0, self.env.recovery_until-self.env.t_steps)*p.Ts, 2)}

    def run(self):
        Ts = self.p.Ts; last = time.perf_counter(); acc = 0.0
        while True:
            now = time.perf_counter(); dt = min(now - last, 0.1); last = now
            with self.lock:
                if not self.paused:
                    acc += self.speed * dt / (Ts * max(1, self.env.action_repeat))   # acc en decisiones
                    n = int(acc); acc -= n
                    for _ in range(min(n, 1500)):
                        if self.end_wall is not None: break
                        try:
                            act = self.choose()
                        except Exception as ex:      # p.ej. red incompatible con la observacion: no matar el hilo
                            print("[sim] error en la politica (%s); paso a modo zero" % ex); self.mode = "zero"; act = self.choose()
                        self.obs, r, term, trunc, _ = self.env.step(act)
                        self.ep_ret += r
                        if term or trunc:
                            self.status = "LIMITE ALCANZADO (r=-500)" if term else "EPISODIO COMPLETO"
                            self.end_wall = now; break
                    if self.end_wall is not None and now - self.end_wall > 1.2: self.reset_ep()
                if self.train_proc is not None and not self.train_done:
                    rc = self.train_proc.poll()
                    if rc is not None:
                        self.train_done = True; self.train_exit = rc
                        final_paths = [f for f in [self.a.policy] + glob.glob(self.a.policy + ".snapshot-*.json") if os.path.isfile(f)]
                        final_path = max(final_paths, key=os.path.getmtime) if final_paths else None
                        if rc == 0 and final_path:
                            try:
                                self.policy = MLPPolicy.from_json(final_path)
                                self.live = None; self.mode = "policy"; self._apply_meta(self.policy)
                                self.train_message = "Entrenamiento terminado: red final cargada"
                            except Exception as ex:
                                self.train_message = "No se pudo cargar red final: " + str(ex)
                        else:
                            self.train_message = "Entrenamiento interrumpido (código %s); revisar checkpoints" % rc
                self._publish()
            time.sleep(1 / 120)


class Handler(BaseHTTPRequestHandler):
    sim = None
    protocol_version = "HTTP/1.1"

    def log_message(self, *a): pass

    def do_GET(self):
        if self.path.startswith("/stream"):
            self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive"); self.send_header("X-Accel-Buffering", "no"); self.end_headers()
            try:
                while True:
                    self.wfile.write(("data: %s\n\n" % json.dumps(self.sim.snap)).encode()); self.wfile.flush()
                    time.sleep(1 / 15)
            except (BrokenPipeError, ConnectionResetError, OSError):
                return
            return
        if self.path.startswith("/health"):
            data = json.dumps({"ok": True, "training": not self.sim.train_done if self.sim.train_proc else False}).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data); return
        if self.path.startswith("/favicon"):
            self.send_response(204); self.send_header("Content-Length", "0"); self.end_headers(); return
        path = "/index.html" if self.path in ("/", "") else self.path.split("?")[0]
        fp = os.path.normpath(os.path.join(WEB, path.lstrip("/")))
        if not fp.startswith(WEB) or not os.path.isfile(fp):
            self.send_response(404); self.send_header("Content-Length", "0"); self.end_headers(); return
        data = open(fp, "rb").read()
        self.send_response(200); self.send_header("Content-Type", MIME.get(os.path.splitext(fp)[1], "application/octet-stream"))
        self.send_header("Content-Length", str(len(data))); self.send_header("Cache-Control", "no-cache"); self.end_headers(); self.wfile.write(data)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        try:
            self.sim.command(json.loads(self.rfile.read(n) or b"{}"))
        except Exception as ex:
            print("[cmd] error:", ex)
            data = json.dumps({"error": str(ex)}).encode()
            self.send_response(400); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data); return
        self.send_response(204); self.send_header("Content-Length", "0"); self.end_headers()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="policy", choices=MODES)
    ap.add_argument("--policy", default="agent_policy.json")
    ap.add_argument("--live-file", default="live_policy.json")
    ap.add_argument("--params", default=None)
    ap.add_argument("--model", default="linear", choices=["linear", "nonlinear"])
    ap.add_argument("--init-deg", nargs=2, type=float, default=[15.0, 30.0])
    ap.add_argument("--episode-seconds", type=float, default=5.0)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--epsilon", type=float, default=0.0)
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--train", action="store_true", help="lanza aero2_trainer.py y muestra el entrenamiento en vivo")
    ap.add_argument("--episodes", type=int, default=800)
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--seed", type=int, default=None)
    a = ap.parse_args()
    base = os.path.dirname(os.path.abspath(__file__))
    for attr in ("policy", "live_file"):
        val = getattr(a, attr)
        if not os.path.isabs(val): setattr(a, attr, os.path.join(base, val))
    proc = None
    if a.train:
        if os.path.exists(a.live_file): os.remove(a.live_file)
        cmd = [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "aero2_trainer.py"), "--episodes", str(a.episodes),
               "--live-file", a.live_file, "--final-file", a.policy, "--model", a.model, "--init-deg", str(a.init_deg[0]), str(a.init_deg[1])]
        if a.params: cmd += ["--params", a.params]
        proc = subprocess.Popen(cmd, cwd=base); print("[train] lanzado:", " ".join(cmd))
    sim = Sim(a); sim.train_proc = proc; Handler.sim = sim
    threading.Thread(target=sim.run, daemon=True).start()
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler); srv.daemon_threads = True
    url = "http://localhost:%d" % a.port
    print("Visor en", url, " (Ctrl+C para salir)")
    if not a.no_browser: threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if proc and proc.poll() is None:
            proc.send_signal(__import__("signal").SIGINT)
            try: proc.wait(timeout=8)
            except subprocess.TimeoutExpired: proc.terminate()


if __name__ == "__main__":
    main()
