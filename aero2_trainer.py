"""Entrenamiento DQN (Double DQN, NumPy puro) del Quanser Aero 2. Escribe live_policy.json cada episodio,
que el visor web recarga en vivo.   python aero2_trainer.py --episodes 800
Hiperparametros equivalentes a tu ent_rl.m: gamma .99, buffer 1e5, batch 128, target cada 100, Adam 1e-3,
grad-clip 1, epsilon 1 -> 0.05 con decay 1e-4, red 4-64-64-9.
Desviaciones (necesarias para que aprenda): condicion inicial aleatoria, action_repeat y integrator_gain (ver README)."""
import argparse, json, os, time, csv, signal, uuid, glob, shutil
import numpy as np
from aero2_params import Aero2Params
from aero2_env import Aero2Env


class QNet:
    def __init__(self, sizes, rng):
        self.W, self.b = [], []
        for i in range(len(sizes) - 1):
            lim = np.sqrt(6.0 / (sizes[i] + sizes[i + 1]))
            self.W.append(rng.uniform(-lim, lim, (sizes[i + 1], sizes[i])).astype(np.float32))
            self.b.append(np.zeros(sizes[i + 1], np.float32))

    def forward(self, x):
        acts = [x]; h = x; n = len(self.W)
        for i in range(n):
            z = h @ self.W[i].T + self.b[i]
            h = np.maximum(z, 0) if i < n - 1 else z
            acts.append(h)
        return h, acts

    def grads(self, acts, dout):
        n = len(self.W); gW = [None] * n; gb = [None] * n; d = dout
        for i in reversed(range(n)):
            gW[i] = d.T @ acts[i]; gb[i] = d.sum(0)
            if i > 0:
                d = (d @ self.W[i]) * (acts[i] > 0)
        return gW, gb

    def copy_from(self, o):
        self.W = [w.copy() for w in o.W]; self.b = [b.copy() for b in o.b]


class Adam:
    def __init__(self, net, lr=1e-3, b1=0.9, b2=0.999, eps=1e-8):
        self.lr, self.b1, self.b2, self.eps, self.t = lr, b1, b2, eps, 0
        self.p = net.W + net.b
        self.m = [np.zeros_like(x) for x in self.p]; self.v = [np.zeros_like(x) for x in self.p]

    def step(self, grads, clip=1.0):
        norm = np.sqrt(sum(float((g ** 2).sum()) for g in grads))
        if clip and norm > clip:
            grads = [g * (clip / norm) for g in grads]
        self.t += 1
        for i, g in enumerate(grads):
            self.m[i] = self.b1 * self.m[i] + (1 - self.b1) * g
            self.v[i] = self.b2 * self.v[i] + (1 - self.b2) * g * g
            mh = self.m[i] / (1 - self.b1 ** self.t); vh = self.v[i] / (1 - self.b2 ** self.t)
            self.p[i] -= (self.lr * mh / (np.sqrt(vh) + self.eps)).astype(np.float32)


def export(net, action_set, path, meta):
    """Publica un JSON completo sin perder el entrenamiento si Windows bloquea el destino.

    En Windows os.replace puede fallar si otro proceso tiene abierto el JSON.
    Si eso ocurre, se publica un snapshot versionado y el visor lo detecta.
    """
    layers = []
    for i in range(len(net.W)):
        layers.append({"type": "fc", "W": net.W[i].tolist(), "b": net.b[i].tolist()})
        if i < len(net.W) - 1:
            layers.append({"type": "relu"})
    path = os.path.abspath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + "." + uuid.uuid4().hex + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"layers": layers, "action_set": np.asarray(action_set).T.tolist(), "meta": meta}, f)
        f.flush()
        os.fsync(f.fileno())
    try:
        for attempt in range(5):
            try:
                os.replace(tmp, path)
                result = path
                break
            except PermissionError:
                if attempt < 4:
                    time.sleep(0.05 * (attempt + 1))
        else:
            # El nombre de destino es nuevo: no hay lector que pueda bloquearlo.
            result = path + ".snapshot-" + uuid.uuid4().hex + ".json"
            os.replace(tmp, result)
            print("[guardado] Windows bloqueó %s; snapshot seguro: %s" % (path, result), flush=True)
    finally:
        if os.path.exists(tmp):
            try: os.unlink(tmp)
            except OSError: pass
    # Evitar crecimiento ilimitado y no tocar snapshots abiertos por el visor.
    snapshots = sorted(glob.glob(path + ".snapshot-*.json"), key=os.path.getmtime, reverse=True)
    for old in snapshots[5:]:
        try: os.unlink(old)
        except OSError: pass
    return result


def import_policy(path, expected_obs, expected_actions, action_set):
    """Importa pesos exportados; comprueba geometría, acciones y activación ReLU."""
    from aero2_policy import MLPPolicy
    policy = MLPPolicy.from_json(path)
    fc = [layer for layer in policy.layers if layer["type"] == "fc"]
    if not fc:
        raise ValueError("El JSON no contiene capas fully-connected.")
    if any(layer["type"] not in ("fc", "relu") for layer in policy.layers):
        raise ValueError("Solo se pueden continuar modelos con activaciones ReLU.")
    if int(fc[0]["W"].shape[1]) != expected_obs or int(fc[-1]["W"].shape[0]) != expected_actions:
        raise ValueError(f"Dimensiones incompatibles: JSON {[fc[0]['W'].shape[1], fc[-1]['W'].shape[0]]}, entorno {[expected_obs, expected_actions]}. Verifica --no-obs-voltage.")
    if policy.action_set is None or policy.action_set.shape != action_set.shape or not np.allclose(policy.action_set, action_set, atol=1e-6):
        raise ValueError("El action_set del JSON no corresponde al del entorno; no es seguro reanudar.")
    for i, layer in enumerate(policy.layers):
        expected = "fc" if i % 2 == 0 else "relu"
        if layer["type"] != expected:
            raise ValueError("Arquitectura incompatible con QNet (fc, relu alternados).")
    sizes = [expected_obs] + [int(l["W"].shape[0]) for l in fc]
    for i, l in enumerate(fc):
        if l["W"].shape != (sizes[i+1], sizes[i]):
            raise ValueError("Dimensiones de capas incompatibles.")
    return policy, sizes


def widen_preserving_function(source, new_hidden, rng):
    """Net2Wider: duplica neuronas y distribuye sus pesos salientes, sin cambiar Q(s,a)."""
    old_sizes = [source.W[0].shape[1]] + [w.shape[0] for w in source.W]
    desired = [old_sizes[0]] + list(new_hidden) + [old_sizes[-1]]
    if len(desired) != len(old_sizes):
        raise ValueError("La expansión conserva la cantidad de capas ocultas; usa --hidden con dos tamaños.")
    if any(new < old for new, old in zip(desired[1:-1], old_sizes[1:-1])):
        raise ValueError("No es posible reducir capas sin perder pesos. Los tamaños nuevos deben ser >= originales.")
    indices = [np.arange(old_sizes[0])]
    for old, new in zip(old_sizes[1:-1], desired[1:-1]):
        mapping = np.concatenate([np.arange(old), rng.integers(0, old, new-old)])
        indices.append(mapping)
    indices.append(np.arange(old_sizes[-1]))
    dest = QNet(desired, rng)
    for i, (w,b) in enumerate(zip(source.W, source.b)):
        prev_ids, curr_ids = indices[i], indices[i+1]
        counts = np.bincount(prev_ids, minlength=w.shape[1]).astype(np.float32)
        dest.W[i] = (w[np.ix_(curr_ids, prev_ids)] / counts[prev_ids][None,:]).astype(np.float32)
        dest.b[i] = b[curr_ids].copy()
    return dest


def evaluate_policy(q, env, seeds, max_steps=None):
    scores = []
    for seed in seeds:
        obs, _ = env.reset(seed=int(seed)); ret=0.0; done=False
        while not done:
            act = int(np.argmax(q.forward(obs[None,:])[0][0]))
            obs, rew, term, trunc, _ = env.step(act)
            ret += float(rew); done = term or trunc
        scores.append(ret)
    return float(np.mean(scores))


def main():
    ap = argparse.ArgumentParser(description="Entrenador DQN con continuidad de pesos, expansión sin pérdida y selección por evaluación")
    ap.add_argument("--episodes", type=int, default=800, help="episodios ADICIONALES")
    ap.add_argument("--resume", type=str, default=None, help="JSON de la red anterior (best_policy.json o agent_policy.json)")
    ap.add_argument("--hidden", nargs=2, type=int, default=None, metavar=("H1", "H2"), help="nueva anchura, p.ej. --hidden 128 128")
    ap.add_argument("--lr", type=float, default=None, help="por defecto 0.0002 con --resume, 0.001 sin él")
    ap.add_argument("--epsilon-start", type=float, default=None, help="por defecto 0.20 con --resume, 1 sin él")
    ap.add_argument("--epsilon-min", type=float, default=0.03)
    ap.add_argument("--epsilon-decay", type=float, default=2e-5)
    ap.add_argument("--gamma", type=float, default=0.99)
    ap.add_argument("--eval-every", type=int, default=20)
    ap.add_argument("--eval-episodes", type=int, default=8)
    ap.add_argument("--save-every", type=int, default=10)
    ap.add_argument("--best-file", default="best_policy.json")
    ap.add_argument("--log-file", default="training_log.csv")
    ap.add_argument("--episode-seconds", type=float, default=5.0)
    ap.add_argument("--action-repeat", type=int, default=None)
    ap.add_argument("--integrator-gain", type=float, default=None)
    ap.add_argument("--init-deg", nargs=2, type=float, default=[15,30])
    ap.add_argument("--params", default=None)
    ap.add_argument("--model", default="linear", choices=["linear","nonlinear"])
    ap.add_argument("--no-obs-voltage", action="store_true")
    ap.add_argument("--live-file", default="live_policy.json")
    ap.add_argument("--final-file", default="agent_policy.json")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--train-every", type=int, default=1)
    ap.add_argument("--warmup", type=int, default=None)
    a = ap.parse_args()
    if a.episodes < 1 or a.eval_every < 1 or a.eval_episodes < 1 or a.save_every < 1:
        ap.error("episodios y frecuencias deben ser positivos")
    # Los pesos originales NUNCA se pierden aunque un usuario reutilice rutas de salida.
    if a.resume:
        source = os.path.abspath(a.resume)
        for destination in (a.final_file, a.best_file, a.live_file):
            if source == os.path.abspath(destination):
                backup = source + ".original-" + time.strftime("%Y%m%d-%H%M%S") + ".json"
                shutil.copy2(source, backup)
                print("[respaldo] política fuente guardada en:", backup, flush=True)
                break
    rng = np.random.default_rng(a.seed)
    previous_meta = {}
    # Recuperar parámetros importantes para NO cambiar accidentalmente la dinámica.
    if a.resume:
        with open(a.resume, encoding="utf-8") as f:
            previous_meta = json.load(f).get("meta", {})
    a.action_repeat = a.action_repeat if a.action_repeat is not None else int(previous_meta.get("action_repeat",10))
    a.integrator_gain = a.integrator_gain if a.integrator_gain is not None else float(previous_meta.get("integrator_gain",10.0))
    a.lr = a.lr if a.lr is not None else (2e-4 if a.resume else 1e-3)
    a.epsilon_start = a.epsilon_start if a.epsilon_start is not None else (0.20 if a.resume else 1.0)
    a.warmup = a.warmup if a.warmup is not None else (512 if a.resume else 1000)
    p = Aero2Params.load(a.params); p.integrator_gain = a.integrator_gain
    env = Aero2Env(p, model=a.model, max_steps=int(a.episode_seconds/p.Ts), init_deg=tuple(a.init_deg), action_repeat=a.action_repeat, obs_voltage=not a.no_obs_voltage)
    nO, nA = env.observation_space.shape[0], env.action_space.n
    if a.resume:
        policy, sizes = import_policy(a.resume, nO, nA, env.action_set)
        q = QNet(sizes, rng)
        fc = [layer for layer in policy.layers if layer["type"] == "fc"]
        q.W = [np.asarray(l["W"],np.float32).copy() for l in fc]
        q.b = [np.asarray(l["b"],np.float32).copy() for l in fc]
        if a.hidden:
            prior = q
            q = widen_preserving_function(prior, a.hidden, rng)
            sample = rng.normal(0,0.3,(64,nO)).astype(np.float32)
            difference = np.max(np.abs(prior.forward(sample)[0] - q.forward(sample)[0]))
            print(f"[expansión] {sizes} => {[nO,*a.hidden,nA]}; diferencia Q máxima: {difference:.6g}",flush=True)
            if not np.allclose(prior.forward(sample)[0], q.forward(sample)[0], rtol=1e-4, atol=2e-4):
                raise RuntimeError("La ampliación no conservó la función de la red.")
        else:
            print(f"[continuación] pesos recuperados de {a.resume}: {sizes}",flush=True)
    else:
        q = QNet([nO,*(a.hidden or [64,64]),nA],rng)
    qt = QNet([nO]+[w.shape[0] for w in q.W],rng); qt.copy_from(q)
    opt=Adam(q,a.lr)
    N,B,tgt_every=100000,128,100
    S=np.zeros((N,nO),np.float32); S2=np.zeros_like(S)
    A=np.zeros(N,np.int64); R=np.zeros(N,np.float32); D=np.zeros(N,np.float32)
    ptr=size=steps=0
    eps=max(a.epsilon_min,a.epsilon_start)
    interrupted=False
    def on_signal(signum,frame):
        nonlocal interrupted
        interrupted=True
    signal.signal(signal.SIGINT,on_signal); signal.signal(signal.SIGTERM,on_signal)
    old_ep=int(previous_meta.get("episodio_entrenamiento",0)) if a.resume else 0
    base_meta={"action_repeat":a.action_repeat,"integrator_gain":a.integrator_gain,"entrenador":"python", "obs_voltage":not a.no_obs_voltage,"model":a.model,"lr":a.lr,"resume_source":a.resume or "", "hidden":[w.shape[0] for w in q.W[:-1]]}
    # Guardar la nueva red inicial sin sobrescribir la fuente de entrenamiento.
    export(q,env.action_set,a.live_file,dict(base_meta,episodio_entrenamiento=old_ep))
    log_exists=os.path.exists(a.log_file) and os.path.getsize(a.log_file)>0
    log=open(a.log_file,"a",newline="",encoding="utf-8")
    lw=csv.writer(log)
    if not log_exists: lw.writerow(["episode","return","avg20","epsilon","evaluation"])
    returns=[]; best=-float("inf"); last_ep=old_ep; last_eval=float("nan")
    # Valorar el modelo anterior con los mismos seeds que los futuros modelos.
    seeds=list(range(101,101+a.eval_episodes))
    if a.resume:
        best=evaluate_policy(q,env,seeds)
        print(f"[evaluación] política recuperada: {best:.3f} (sin exploración, {len(seeds)} episodios)",flush=True)
        # El mejor archivo nuevo se publica solo fuera de la fuente si coinciden rutas.
        if os.path.abspath(a.best_file)!=os.path.abspath(a.resume):
            export(q,env.action_set,a.best_file,dict(base_meta,episodio_entrenamiento=old_ep,evaluacion=best))
    t0=time.time()
    try:
        for k in range(1,a.episodes+1):
            if interrupted: break
            ep=old_ep+k
            obs,_=env.reset(seed=int(rng.integers(1<<30))); done=False; ret=0.0
            while not done and not interrupted:
                act=int(rng.integers(nA)) if rng.random()<eps else int(np.argmax(q.forward(obs[None,:])[0][0]))
                obs2,r,term,trunc,_=env.step(act)
                S[ptr],A[ptr],R[ptr],S2[ptr],D[ptr]=obs,act,r,obs2,float(term)
                ptr=(ptr+1)%N; size=min(size+1,N); obs=obs2; ret+=r; steps+=1; done=term or trunc
                eps=max(a.epsilon_min,eps*(1-a.epsilon_decay))
                if size>=a.warmup and steps%a.train_every==0:
                    idx=rng.integers(0,size,B)
                    qn_t=qt.forward(S2[idx])[0]
                    a_star=np.argmax(q.forward(S2[idx])[0],axis=1)
                    y=R[idx]+a.gamma*(1-D[idx])*qn_t[np.arange(B),a_star]
                    qs,acts=q.forward(S[idx]); delta=qs[np.arange(B),A[idx]]-y
                    # Huber: evita gradientes descontrolados ante penalizaciones grandes (-500).
                    dout=np.zeros_like(qs); dout[np.arange(B),A[idx]]=np.clip(delta,-1.0,1.0)/B
                    gW,gb=q.grads(acts,dout); opt.step(gW+gb)
                if steps%tgt_every==0: qt.copy_from(q)
            if interrupted: break
            last_ep=ep; returns.append(ret); avg=float(np.mean(returns[-20:]))
            meta=dict(base_meta,episodio_entrenamiento=ep,retorno=round(ret,2),prom20=round(avg,2),epsilon=round(eps,4))
            if k%a.eval_every==0 or k==a.episodes:
                last_eval=evaluate_policy(q,env,seeds)
                meta["evaluacion"]=round(last_eval,3)
                if last_eval>best:
                    best=last_eval
                    export(q,env.action_set,a.best_file,dict(meta,best_evaluacion=best))
                    print(f"  [mejora] nueva mejor evaluación {best:.3f} -> {a.best_file}",flush=True)
            if k%a.save_every==0:
                export(q,env.action_set,a.final_file,dict(meta,checkpoint=True))
            if k%5==0 or k==a.episodes:
                export(q,env.action_set,a.live_file,meta)
            lw.writerow([ep,ret,avg,eps,last_eval]); log.flush()
            print(f"ep {ep:5d} retorno {ret:9.1f} prom20 {avg:9.1f} eps {eps:.3f} eval {last_eval:9.1f} {time.time()-t0:6.0f}s",flush=True)
    finally:
        saved=export(q,env.action_set,a.final_file,dict(base_meta,episodio_entrenamiento=last_ep,prom20=float(np.mean(returns[-20:])) if returns else None,interrupted=interrupted,mejor_evaluacion=best))
        export(q,env.action_set,a.live_file,dict(base_meta,episodio_entrenamiento=last_ep,interrupted=interrupted))
        log.close()
        print("Red final guardada ->",saved,"episodio:",last_ep,"mejor evaluación:",best,flush=True)

if __name__=="__main__":
    main()
