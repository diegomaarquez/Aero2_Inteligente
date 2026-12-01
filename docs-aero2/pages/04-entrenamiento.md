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

## Gráfica y registro de entrenamiento

<figure class="aero-results-figure">
  <img src="{{ '/assets/grafica_ent.jpeg' | relative_url }}" alt="Retorno por episodio y promedio móvil de 20 episodios durante el entrenamiento">
  <figcaption>Captura del entrenamiento: retorno por episodio (gris) y promedio de 20 episodios (verde), aproximadamente entre los episodios 5 y 110.</figcaption>
</figure>

El archivo `training_log.csv` reúne 6.926 filas de cuatro ejecuciones
concatenadas; cada reinicio del contador `episode` marca una ejecución nueva.
Los resultados de evaluación disponibles en el registro son:

| Ejecución | Episodios | Evaluación greedy |
|:--|--:|:--|
| 1 | 1–5000 | No registrada |
| 2 | 1–480 | Mejor: -116.461 (episodio 160); última: -129.557 |
| 3 | 1–1274 | Mejor: -115.781 (episodio 200); última: -164.684 |
| 4 | 1–172 | Mejor: -120.184 (episodio 80); última: -134.684 |

Las recompensas son retornos acumulados penalizados: un valor más cercano a
cero es mejor. El CSV no identifica la política ni los parámetros de cada
ejecución, por lo que estos bloques no se deben atribuir automáticamente a
una arquitectura o checkpoint concreto.

<details class="aero-training-log" data-csv-url="{{ '/assets/training_log.csv' | relative_url }}">
  <summary>Explorar las 6.926 filas del CSV</summary>
  <div class="aero-training-log__body">
    <p>La tabla muestra 100 filas por página. Las celdas vacías indican que esa ejecución no registró evaluación.</p>
    <p><a href="{{ '/assets/training_log.csv' | relative_url }}" download>Descargar el CSV completo</a></p>
    <p class="aero-training-log__status" role="status" aria-live="polite">La tabla se carga al abrir esta sección.</p>
    <div class="aero-training-log__table-wrap">
      <table>
        <thead>
          <tr>
            <th scope="col">Ejecución</th>
            <th scope="col">Episodio</th>
            <th scope="col">Retorno</th>
            <th scope="col">Promedio 20</th>
            <th scope="col">Épsilon</th>
            <th scope="col">Evaluación greedy</th>
          </tr>
        </thead>
        <tbody></tbody>
      </table>
    </div>
    <div class="aero-training-log__controls">
      <button type="button" data-log-previous disabled>Anterior</button>
      <span data-log-page></span>
      <button type="button" data-log-next disabled>Siguiente</button>
    </div>
  </div>
</details>

