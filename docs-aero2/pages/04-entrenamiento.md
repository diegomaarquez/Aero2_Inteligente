---
title: Entrenamiento y resultados
layout: default
nav_order: 4
permalink: /pages/03-entrenamiento/
---

# Entrenamiento y resultados

## Simulador desarrollado por el equipo

El entorno de la imagen es el simulador del Aero 2 que diseñamos e
implementamos como equipo. Combina una representación 3D de la planta con
controles para reiniciar e introducir perturbaciones, y paneles para observar
los ángulos de cabeceo y guiñada, los voltajes y el retorno de entrenamiento.
En este simulador entrenamos el agente Double DQN antes de probarlo en el
hardware físico: los episodios permiten que la política interactúe con el
modelo mientras observamos su respuesta y evolución.

<figure class="aero-results-figure">
  <img src="{{ '/assets/Simulador.jpeg' | relative_url }}" alt="Simulador 3D del Quanser Aero 2 desarrollado por el equipo, con controles y gráficas de ángulos, voltajes y retorno de entrenamiento">
  <figcaption>Simulador del Aero 2 diseñado e implementado por el equipo y utilizado como entorno para entrenar y observar el agente Double DQN.</figcaption>
</figure>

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

## Respuesta de la planta

Las siguientes gráficas corresponden a pruebas realizadas en la planta física
Quanser Aero 2 y muestran las señales de cabeceo, guiñada y sus entradas de
control en una ventana aproximada de 0 a 26,7 s:

<figure class="aero-results-figure">
  <img src="{{ '/assets/graficas.png' | relative_url }}" alt="Gráficas de yaw, entrada de yaw, cabeceo y entrada de cabeceo de la planta Aero 2">
  <figcaption>Registro experimental en el Aero 2 real. Arriba: yaw y su entrada de control. Abajo: cabeceo y su entrada de control.</figcaption>
</figure>

Yaw presenta una caída alrededor de los 11 s y después retorna gradualmente
hacia cero. Cabeceo muestra oscilaciones pronunciadas, mientras las entradas
de control cambian durante esos transitorios. La captura no incluye referencias
ni unidades para las señales `Gain`; por ello no permite calcular error de
seguimiento o sobreimpulso.

## Políticas registradas

| Archivo | Episodio guardado | Red | Tasa de aprendizaje | Evaluación greedy |
|:--|--:|:--:|--:|:--|
| `agent_policy.json` | 480 | 6-64-64-9 | `1e-3` | Mejor: -116.461 |
| `best_policy.json` | 160 | 6-64-64-9 | `1e-3` | -116.461 |
| `refined_policy.json` | 3062 | 6-128-128-9 | `2e-4` | Última: -209.061; mejor: -121.054 |
| `best_refined_policy.json` | 2070 | 6-128-128-9 | `2e-4` | -121.054 |

La evaluación es greedy, sin exploración, sobre ocho episodios deterministas
con semillas 101–108. En este retorno penalizado, un valor más cercano a cero es
mejor; la evaluación refinada registrada no supera la mejor evaluación base.
Los JSON no guardan los parámetros físicos de la evaluación, así que las
cifras no deben interpretarse como validación con parámetros identificados.

## Prueba en hardware

El agente de control se probó en la planta física Aero 2. El video y las
gráficas documentan esa prueba; en el video se observa la estabilización y la
recuperación del sistema después de una perturbación. Los registros no indican
qué checkpoint o versión exacta de la política se usó en hardware.

<figure class="aero-results-figure">
  <img src="{{ '/assets/simulink-hardware.png' | relative_url }}" alt="Diagrama de Simulink para ejecutar el control del Aero 2 en hardware mediante bloques HIL">
  <figcaption>Interfaz de control en Simulink utilizada durante la ejecución con el hardware Aero 2.</figcaption>
</figure>

El diagrama muestra dos lazos principales de regulación: uno para cabeceo
(`pitch`) y otro para guiñada (`yaw`). En cada lazo se compara el ángulo
medido con su referencia, se aplica una acción de control PID y se genera el
voltaje correspondiente para el motor. Los bloques `HIL Read` y `HIL Write`
se usan para adquirir estados de la planta y escribir las señales de control
en las interfaces Quanser. La adquisición incluye los ángulos derivados,
la velocidad filtrada y el estado de los motores; las lecturas pasan por
filtros de paso bajo antes de convertirse en condiciones utilizadas por los
lazos.

El diagrama también muestra bloques para habilitar o deshabilitar el control,
detectar el motor y cambiar el color de indicadores. Esto confirma que la
prueba requirió una interfaz de operación y supervisión además de la política
neuronal. Sin embargo, la captura no identifica los valores exactos de las
ganancias PID, el modelo HIL instalado, la versión del agente cargada ni las
condiciones iniciales; por ello no permite reproducir ni validar cuantitativamente
la respuesta de hardware.

<figure class="aero-results-figure">
  <video controls playsinline preload="metadata" aria-label="Demostración de estabilización y recuperación de la planta Aero 2">
    <source src="{{ '/assets/demostracion.mp4' | relative_url }}" type="video/mp4">
    Tu navegador no admite video HTML5. <a href="{{ '/assets/demostracion.mp4' | relative_url }}">Descargar la demostración</a>.
  </video>
  <figcaption>Prueba en hardware Aero 2 con Simulink y señales de MATLAB visibles.</figcaption>
</figure>

### Integridad de los registros

`training_log.csv` contiene 6.926 filas de cuatro ejecuciones (5.000, 480,
1.274 y 172 episodios). El contador vuelve a 1 al comenzar cada ejecución.
Las primeras 5.000 filas no incluyen evaluación; las 1.926 restantes sí,
aunque esa quinta columna falta en el encabezado. La tabla desplegable deja
vacío ese dato cuando no existe.

`training_log_refined.csv` registra episodios 1071–3062. Como los CSV no
identifican de forma común la política y sus parámetros, no se combinan con
`training_log.csv` para comparar checkpoints.

