## Actualización: persistencia, conexión, perturbaciones y yaw

- Entrenamiento: guarda `agent_policy.json` **cada 10 episodios y al finalizar**, incluso cuando se recibe SIGINT/SIGTERM al cierre de un episodio. `best_policy.json` conserva la mejor evaluación determinista registrada cada 20 episodios. Los archivos se escriben por reemplazo atómico. Los archivos se crean en el directorio del proyecto al lanzar desde `aero2_server.py`. Si lanzas el entrenador directamente desde otra carpeta, pasa rutas absolutas con `--final-file` y `--live-file`.
- El servidor detecta la finalización del subproceso y carga automáticamente `agent_policy.json` en modo `policy`; informa estado en pantalla. `GET /health` permite verificar que responde.
- SSE se envía a 15 Hz para reducir presión sobre sockets; `EventSource` se reconecta automáticamente. Los comandos informan fallas en consola en vez de silenciarlas.
- Golpes: `±0.12 rad/s` pitch, `±0.2 rad/s` yaw, con saturación absoluta de `0.25/0.35 rad/s`; cada golpe concede al menos 8 s adicionales del episodio para recuperación. Topes amortiguados evitan que una perturbación instantánea termine la prueba durante ese plazo. Esto es un modelo de prueba, **no una validación experimental del Aero 2**.
- Yaw (`psi`, giro visual alrededor de Z): `±150°` = **300° total**, configurable mediante `psi_lim` en `aero2_params.json`. Si existe JSON de parámetros, sus valores tienen precedencia. El movimiento físico autorizado debe validarse contra topes y cableado del equipo real antes de usar hardware.
- Las políticas antiguas fueron entrenadas con límites más pequeños. Para aprovechar el rango nuevo conviene **reentrenar**. Los cambios afectan al simulador, no modifican el hardware.

# Quanser Aero 2 (2-DOF) · simulación y entrenamiento en Python + visor 3D en el navegador

Todo el cálculo (física, red, entrenamiento) corre en Python. El navegador solo dibuja (three.js, incluido en `web/vendor`,
no necesita internet ni instalar nada de JS). Ya no hay PyVista/VTK.

## Instalar (Python 3.8+)
    python -m pip install --upgrade pip
    python -m pip install numpy scipy "gymnasium==0.29.1"      # en Python >= 3.9 basta: pip install -r requirements.txt

## Ejecutar
| Quiero… | Comando |
|---|---|
| Ver una red ya entrenada (incluyo una de ejemplo, `agent_policy.json`) | `python aero2_server.py` |
| **Entrenar en Python y verlo en vivo** | `python aero2_server.py --train --episodes 800` |
| Ver el entrenamiento de MATLAB en vivo | `python aero2_server.py --mode live` (MATLAB escribe `live_policy.json`) |
| Controlar tú a mano | `python aero2_server.py --mode manual` |
Se abre `http://localhost:8000`. Solo entrenar, sin visor: `python aero2_trainer.py --episodes 800`
(escribe `live_policy.json`, `best_policy.json` y al final `agent_policy.json`).

En el navegador: arrastrar = orbitar, rueda = zoom, botones/teclas para pausa, reset, golpes (K/L), velocidad,
modo (policy/live/zero/random/manual) y ε. Gráficas de ángulos, voltajes y retorno de entrenamiento.

## Archivos
`aero2_env.py` entorno Gymnasium · `aero2_trainer.py` Double-DQN en NumPy (red entrenada 6-64-64-9; entrada de 4 valores opcional pero incompatible con esas políticas)
· `aero2_server.py` simula y transmite al navegador · `aero2_policy.py` carga la red · `web/` visor 3D 1:1 ·
`matlab/` exportación desde MATLAB (`export_agent_for_python.m`, `rl_live_hook.m`, `export_params_for_python.m`, `ent_rl_live.m`).

## Importante: diferencias respecto a tu Simulink (por qué el entrenador de Python las incluye)
1. **Observación con voltajes (6 entradas).** Tu observación `[θ, ψ, θ̇, ψ̇]` no contiene Vp, Vy (estado de los integradores), pero la
   dinámica depende de ellos. Con 4 entradas mi DQN terminó *peor que no hacer nada* (retorno −1230 vs −428); con 6 llega a ≈ −90…−140
   y un controlador de referencia a ≈ −100. Con `--no-obs-voltage` se usa la de 4.
2. **Condición inicial aleatoria** (±15° pitch, ±30° yaw). En tu Simulink todo parte de 0 = equilibrio y no hacer nada da recompensa 0.
3. **`integrator_gain = 10`**. Tu `Discrete-Time Integrator` multiplica por Ts: Δ=±1.5 mueve el voltaje solo 1.5 V/s, insuficiente para
   corregir 15° en 5 s. (Gain 1 = fiel al Simulink.)
4. **action_repeat = 10** (decisión cada 20 ms en vez de 2 ms). La recompensa se calcula según la función documentada en `aero2_env.py`.
Estos valores viajan en el JSON de la red (`meta`) y el visor los aplica solo. Una red de MATLAB (sin `meta`) se simula como tu Simulink.

## Parámetros físicos
Sin `aero2_params.json` se usan valores típicos del Aero, no los tuyos. En MATLAB: `aero2_parameters; aero2_parameters_id; export_params_for_python`
y copia el JSON junto a los `.py`.

## Probado
Entorno, entrenador (corre ~8 episodios/s), servidor y visor (Chromium headless con WebGL) probados en Linux/Python 3.12.
No probé Python 3.8 ni Windows, ni MATLAB (los `.m` siguen sin probar).


### Hotfix Windows / referencias yaw (2026-11-10)

- Guardado resistente a `PermissionError [WinError 5]`: reintenta reemplazo, y si un lector bloquea el destino escribe `live_policy.json.snapshot-<id>.json` completo. El visor sigue automáticamente el snapshot más reciente.
- La misma protección se aplica a checkpoints y red final. Se conservan hasta cinco snapshots de respaldo por política.
- La referencia roja horizontal y las líneas/escala de la gráfica angular usan `lim` recibido del servidor; por defecto yaw ±150° (300° totales).
- Si se perdió el proceso de entrenamiento original, los JSON anteriores guardan pesos, pero **no** el estado de Adam, memoria replay ni epsilon: no equivalen a reanudar exactamente el episodio 450.
