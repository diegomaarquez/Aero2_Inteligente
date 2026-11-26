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
- aprendizaje inicial: `1e-3`;
- aprendizaje refinado: `2e-4`;
- actualización objetivo: cada 100 pasos;
- recorte de gradiente: 1;
- exploración ε-greedy:
  - entrenamiento inicial: 1.0 a 0.03;
  - continuación: 0.20 a 0.03.

La arquitectura inicial es `6-64-64-9`. La política refinada usa
`6-128-128-9`, producida mediante Net2Wider para conservar aproximadamente
la función previa.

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

