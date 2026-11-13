# Afinar una DQN ya entrenada en Aero2

El ZIP contiene pesos de ejemplo. **Antes de entrenar, sustituye los archivos de ejemplo por tus JSON reales del entrenamiento de 5000 episodios**. La imagen de la carpeta no contiene sus pesos, por lo que NO están incluidos en esta entrega.

Para conservar los pesos originales, copia `best_policy.json`, `agent_policy.json` y `training_log.csv` a una carpeta de respaldo y ejecuta desde PowerShell en la carpeta `aero2_web`:

```powershell
python -m pip install -r requirements.txt
python aero2_trainer.py --resume best_policy.json --hidden 128 128 --episodes 3000 --lr 0.0002 --epsilon-start 0.20 --epsilon-min 0.03 --epsilon-decay 0.00002 --final-file refined_policy.json --best-file best_refined_policy.json --log-file training_log_refined.csv
```

Si `best_policy.json` tiene peor rendimiento que `agent_policy.json`, repite cambiando `--resume agent_policy.json` (guarda los resultados con nombres diferentes). El evaluador utiliza ocho episodios deterministas, sin exploración, y guarda la mejor política según ese promedio en `best_refined_policy.json`, **no** según `prom20`, que incluye exploración.

## Opciones
- Continuar la arquitectura de 64-64: omite `--hidden 128 128`.
- Ampliar sin cambiar las salidas iniciales: `--hidden 128 128`. Utiliza duplicación Net2Wider (no agrega capas).
- Entrenamiento adicional: `--episodes N` se interpreta como N episodios NUEVOS, y el número mostrado en consola suma el valor de `meta.episodio_entrenamiento` del JSON.
- Evaluaciones: `--eval-every 20 --eval-episodes 8` y `--save-every 10`.
- El frontend usa `live_policy.json` durante el entrenamiento. Para visualizar la mejor red terminada, copia `best_refined_policy.json` a `live_policy.json` con el servidor apagado, o selecciona esa ruta en el servidor si admite una opción de política.

## Limitaciones
Los JSON solo incluyen pesos, sesgos y algunas configuraciones: **no contienen** la memoria replay ni el estado de Adam, por lo que es una continuación por *fine-tuning*, no una reanudación bit a bit. El promedio -237.7 depende de la función de recompensa, duración y distribución de estados: por sí solo no demuestra que el controlador sea inestable. El retorno de evaluación sirve para comparar modelos solo cuando se conservan los mismos parámetros y semillas.

No se han modificado los límites físicos ni la definición de las acciones de Aero2. La importación rechaza cambios de dimensiones de observación o de conjunto de acciones incompatibles. Para cambiar de entorno lineal a no lineal, hazlo como experimento separado, no como comparación directa de retornos.
