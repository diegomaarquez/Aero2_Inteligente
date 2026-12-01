---
title: Entrenamiento del agente
layout: default
nav_order: 5
permalink: /pages/04-entrenamiento/
---

# Entrenamiento del agente

## Algoritmo

Se implementa Double DQN con red en línea y red objetivo:

- memoria de repetición: 100,000 transiciones;
- lote: 128;
- descuento `gamma`: 0.99;
- optimizador Adam;
- tasa de aprendizaje inicial: `1e-3`;
- tasa de aprendizaje refinado: `2e-4`;
- actualización objetivo: cada 100 pasos;
- recorte de gradiente: 1;
- exploración ε-greedy:
  - entrenamiento desde cero: 1.0 a 0.03;
  - continuación: 0.20 a 0.03;
  - decaimiento: `2e-5` por paso.

Las políticas del repositorio usan entrada de 6 valores y salida de 9 acciones.
La arquitectura inicial es `6-64-64-9`; la refinada es `6-128-128-9`, ampliada
mediante Net2Wider. Las dos usan observaciones con voltajes (`obs_voltage`).

La configuración registrada en los JSON es `model=linear`,
`action_repeat=10`, `integrator_gain=10` y tasa de aprendizaje `1e-3` o
`2e-4`, según la política. El entrenamiento define episodios de 5 s
(`2500` pasos de 2 ms), condiciones iniciales aleatorias de hasta ±15° en
pitch y ±30° en yaw, y evaluación greedy cada 20 episodios sobre 8 episodios
con semillas 101–108.

## Ejecución

Sin visor:

```bash
python aero2_trainer.py --episodes 800
```

Con servidor y visualización:

```bash
python aero2_server.py --train --episodes 800
```

El servidor queda disponible normalmente en `http://localhost:8000`.

## Continuación

```bash
python aero2_trainer.py \
  --resume best_policy.json \
  --hidden 128 128 \
  --episodes 3000 \
  --lr 0.0002 \
  --epsilon-start 0.20 \
  --epsilon-min 0.03 \
  --epsilon-decay 0.00002 \
  --final-file refined_policy.json \
  --best-file best_refined_policy.json \
  --log-file training_log_refined.csv
```

## Persistencia

Se generan políticas JSON con pesos, sesgos, acciones y metadatos. Debido a
reemplazos de archivos y posibles bloqueos del visor en Windows, el exportador
puede crear snapshots numerados.

Los JSON no contienen memoria replay ni estado de Adam. Por tanto, continuar
desde un JSON es ajuste fino, no reanudación exacta del estado de entrenamiento.

