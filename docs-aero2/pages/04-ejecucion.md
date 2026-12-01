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

## Controles del visor

El visor permite orbitar con el ratón, acercar con la rueda y cambiar entre
política, cero, aleatoria y control manual dentro de la simulación. Estos
controles no configuran ni sustituyen las pruebas realizadas en el hardware.

## Documentos fuente

- [Requisitos del proyecto](../assets/Proyecto_final_control_inteligente_O26%20%281%29.pdf)
- [Código de entrenamiento](https://github.com/diegomaarquez/Aero2_Inteligente/blob/main/aero2_trainer.py)
- [Entorno de simulación](https://github.com/diegomaarquez/Aero2_Inteligente/blob/main/aero2_env.py)
- [Repositorio](https://github.com/diegomaarquez/Aero2_Inteligente)

