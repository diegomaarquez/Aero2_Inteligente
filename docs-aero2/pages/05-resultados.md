---
title: Resultados de simulación
layout: default
nav_order: 6
permalink: /pages/05-resultados/
---

# Resultados de simulación

## Evidencia disponible

La planta tiene dos grados de libertad: cabeceo (`theta`) y yaw (`psi`).
La imagen reúne ambos ángulos y las señales de control asociadas:

<figure class="aero-results-figure">
  <img src="{{ '/assets/graficas.png' | relative_url }}" alt="Cuatro gráficas de la planta Aero 2: ángulo yaw psi, entrada de control VYaw_Gain1, ángulo de cabeceo theta y entrada de control VPitch_Gain.">
  <figcaption>Señales registradas en una ventana aproximada de 0 a 26,7 s. Arriba: yaw y su entrada de control. Abajo: cabeceo y su entrada de control.</figcaption>
</figure>

## Lectura de las gráficas

- **Yaw (`psi`):** se mantiene cerca de cero al inicio; alrededor de los 11 s
  presenta una caída pronunciada, seguida de una excursión positiva y un
  retorno gradual hacia cero.
- **Entrada de yaw (`VYaw_Gain1`):** cambia de forma escalonada y presenta
  acciones positivas y negativas durante el transitorio, antes de volver a
  valores cercanos a su nivel inicial.
- **Cabeceo (`theta`):** muestra oscilaciones marcadas; alcanza un pico
  positivo cercano a los 12 s y uno negativo poco después, seguido de otra
  oscilación positiva y un retorno gradual hacia cero.
- **Entrada de cabeceo (`VPitch_Gain`):** tiene variaciones rápidas y acciones
  de mayor magnitud durante las oscilaciones del cabeceo.

La captura permite reconocer las dos salidas angulares y sus entradas de
control, pero no muestra una referencia superpuesta ni identifica las unidades
de las señales `Gain`. Por ello, no basta para calcular error de seguimiento,
sobreimpulso o desempeño del controlador. Para evaluar esos indicadores se
deben conservar las referencias, unidades, configuración y datos originales;
la imagen por sí sola no sustituye las curvas exportadas ni los registros
reproducibles.

## Demostración en la planta Aero 2

En el video se observa la planta estabilizada; después se aplica una
perturbación manual y el sistema vuelve a su estado inicial. Al fondo se ven
Simulink y las gráficas de MATLAB correspondientes a las señales mostradas en
la captura anterior.

<figure class="aero-results-figure">
  <video controls playsinline preload="metadata" aria-label="Demostración de estabilización y recuperación de la planta Aero 2 después de una perturbación manual">
    <source src="{{ '/assets/demostracion.mp4' | relative_url }}" type="video/mp4">
    Tu navegador no admite video HTML5. <a href="{{ '/assets/demostracion.mp4' | relative_url }}">Descargar la demostración</a>.
  </video>
  <figcaption>La planta recupera su estado inicial tras la perturbación manual; Simulink y las gráficas de MATLAB permanecen visibles al fondo.</figcaption>
</figure>

## Entrenamientos registrados

| Archivo | Episodio guardado | Red | Tasa de aprendizaje | Evaluación greedy registrada |
|:--|--:|:--:|--:|--:|
| `agent_policy.json` | 480 | 6-64-64-9 | `1e-3` | Mejor: -116.461 |
| `best_policy.json` | 160 | 6-64-64-9 | `1e-3` | -116.461 |
| `refined_policy.json` | 3062 | 6-128-128-9 | `2e-4` | Última evaluación: -209.061; mejor: -121.054 |
| `best_refined_policy.json` | 2070 | 6-128-128-9 | `2e-4` | -121.054 |

Las evaluaciones se hacen sin exploración en 8 episodios deterministas con
semillas 101–108. En este retorno acumulado penalizado, un resultado más
cercano a cero es mejor. En los registros disponibles, la política refinada
no supera la evaluación de la política base. Las cifras dependen de conservar:

- duración;
- semilla;
- recompensa;
- límites;
- condición inicial;
- versión de la política.

Los JSON no registran una copia de los parámetros físicos usados. Como el
repositorio no incluye `aero2_params.json`, el entorno usa los valores típicos
de respaldo descritos en la sección de modelo; no se deben presentar como una
evaluación con parámetros identificados.

### Integridad de los registros

`training_log.csv` contiene 6.926 filas repartidas en cuatro ejecuciones
(5.000, 480, 1.274 y 172 episodios). El contador vuelve a 1 al comenzar cada
bloque. Las primeras 5.000 filas tienen cuatro columnas; las 1.926 restantes
añaden la evaluación greedy, aunque el encabezado del archivo no declara esa
quinta columna. Por eso la tabla de entrenamiento deja vacía la evaluación
cuando no está registrada y muestra los límites de cada bloque por separado.

`training_log_refined.csv` contiene registros de los episodios 1071–3062. Como
los registros no incluyen un identificador de política común, no se deben
combinar las ejecuciones ni atribuir cada evaluación a un checkpoint sin
verificar sus metadatos. Para comparar las políticas se usan los metadatos de
los JSON y las evaluaciones correctamente registradas.

## Curvas pendientes

El entregable debe incluir en esta sección:

1. retorno acumulado por episodio;
2. promedio móvil de los últimos 20 episodios;
3. evaluación determinista;
4. `theta`, `psi`, sus velocidades y voltajes ante cambios de referencia;
5. respuesta ante perturbaciones;
6. comparación contra PID/LQR;
7. comparación contra agente nominal bajo variación de parámetros.

La generación de tablas y gráficas reproducibles debe guardar las semillas,
el CSV crudo y el script utilizado.

