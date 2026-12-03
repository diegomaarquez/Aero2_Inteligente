---
title: Ejecución
layout: default
nav_order: 5
permalink: /pages/04-ejecucion/
---

# Ejecución

## Dependencias

La implementación Python requiere Python 3.8 o superior:

```bash
python -m pip install -r requirements.txt
```

Para documentación local con Ruby/Jekyll:

```bash
cd docs-aero2
bundle install
bundle exec jekyll serve
```

Abrir después `http://127.0.0.1:4000/Aero2_Inteligente/` cuando la configuración
use el mismo `baseurl` que GitHub Pages.

## Comandos principales

| Acción | Comando |
|:--|:--|
| Ver política | `python aero2_server.py` |
| Entrenar y visualizar | `python aero2_server.py --train --episodes 800` |
| Entrenar sin visor | `python aero2_trainer.py --episodes 800` |
| Control manual | `python aero2_server.py --mode manual` |
| Ver MATLAB live | `python aero2_server.py --mode live` |

## Exportar los pesos a MATLAB / QUARC

Para cargar en MATLAB Function los pesos de la política entrenada, se pueden
leer las capas de `best_policy.json` y guardarlas en un archivo `.mat`:

```matlab
%% Cargar parámetros físicos y exportar pesos de best_policy.json para QUARC / MATLAB Function
clear; clc;
aero2_parameters;
aero2_parameters_id;

data = jsondecode(fileread('best_policy.json'));

W1 = double(data.layers{1}.W);      % 64x6
b1 = double(data.layers{1}.b(:));   % 64x1
W2 = double(data.layers{3}.W);      % 64x64
b2 = double(data.layers{3}.b(:));   % 64x1
W3 = double(data.layers{5}.W);      % 9x64
b3 = double(data.layers{5}.b(:));   % 9x1
action_set = double(data.action_set); % 2x9 (incrementos de -1.5, 0, +1.5 V)

save('pesos_red_py.mat', 'W1', 'b1', 'W2', 'b2', 'W3', 'b3', 'action_set');
disp('¡Listo! Archivo "pesos_red_py.mat" generado (arquitectura 6 -> 64 -> 64 -> 9).');
```

El script lee el JSON, convierte los pesos, sesgos y acciones a `double`, y
guarda esas variables en `pesos_red_py.mat`. Las posiciones 1, 3 y 5 de
`data.layers` corresponden a las tres capas densas; las posiciones intermedias
son las capas ReLU. Las dimensiones resultantes representan una red de seis
entradas, dos capas ocultas de 64 neuronas y nueve salidas. `action_set` guarda
las nueve combinaciones de incrementos de voltaje en una matriz de 2×9.

Después se puede cargar `pesos_red_py.mat` en MATLAB para que el modelo o la
función MATLAB acceda a esos parámetros. Este paso genera el archivo de pesos;
no configura automáticamente el bloque MATLAB Function. Las dimensiones y los
índices presuponen la arquitectura actual `6-64-64-9`. En el `best_policy.json`
incluido, los incrementos son −1.5, 0 y +1.5 V por eje.

## Controles del visor

El visor permite orbitar con el ratón, acercar con la rueda y cambiar entre
política, cero, aleatoria y control manual dentro de la simulación. Estos
controles no configuran ni sustituyen las pruebas realizadas en el hardware.

## Documentos fuente

- [Requisitos del proyecto](../assets/Proyecto_final_control_inteligente_O26%20%281%29.pdf)
- [Código de entrenamiento](https://github.com/diegomaarquez/Aero2_Inteligente/blob/main/aero2_trainer.py)
- [Entorno de simulación](https://github.com/diegomaarquez/Aero2_Inteligente/blob/main/aero2_env.py)
- [Repositorio](https://github.com/diegomaarquez/Aero2_Inteligente)

