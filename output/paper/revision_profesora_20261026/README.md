# Revisión de código e informe SOM Valparaíso

Versión: 26 de octubre de 2026. Este paquete reúne los **21 scripts 25, 27–46**, dos herramientas para las láminas en inglés, una selección de productos de comprobación y el PDF vigente del informe. La pregunta climática principal se aborda con los códigos **41–46**; los códigos 25–40 documentan el Hito 1 y análisis exploratorios previos. El SOM global antiguo y sus números de nodo no se equiparan a las referencias Historical actuales.

## Lectura recomendada

1. `informe/Tesis_Joaquin_oleaje_incertidumbre_20261026.pdf`: informe compartido de Overleaf, compilado con 61 páginas y sin errores; secciones 3.3–3.7 y conclusiones.
2. `AUDITORIA_INFORME.md`: cifras cotejadas, estado científico y limitaciones.
3. `codigos/41_som_por_modelo_escenario.py`: escalado y PCA ajustados solo con Historical; 45 SOM por modelo/escenario y 3 referencias multimodelo Historical.
4. `codigos/42_comparar_mapas_separados.py`: emparejamiento estructural descriptivo entre mapas separados.
5. `codigos/43_figuras_seleccionadas_som_separados.py`: selección y figuras de estados históricos comparables.
6. `codigos/44_temporal_referencias_historicas.py`: frecuencia anual/mensual y persistencia sobre las referencias fijas.
7. `codigos/45_sintesis_entre_mallas_referencias_historicas.py`: redistribución total y sensibilidad entre mallas.
8. `codigos/46_incertidumbre_redistribucion_historica.py`: remuestreo de años completos para el contraste End menos Mid.

## Cómo se reproduce en una copia nueva del proyecto

Los scripts calculan `BASE = Path(__file__).resolve().parent.parent` y esperan esta estructura:

```text
proyecto/
  codigos/                <- copiar aquí los .py de este paquete
  data/processed/database oleaje viento valparaiso.csv
  data/processed/som/     <- productos previos o carpeta vacía para reproducir todo
```

Con Python y las bibliotecas indicadas en `requirements.txt`, el orden del experimento principal es:

```powershell
python codigos/41_som_por_modelo_escenario.py --phase prepare
python codigos/41_som_por_modelo_escenario.py --phase train
python codigos/41_som_por_modelo_escenario.py --phase compare
python codigos/42_comparar_mapas_separados.py
python codigos/43_figuras_seleccionadas_som_separados.py
python codigos/44_temporal_referencias_historicas.py
python codigos/45_sintesis_entre_mallas_referencias_historicas.py
python codigos/46_incertidumbre_redistribucion_historica.py
```

**Ejecutar solo en una copia nueva o en un entorno cuyos productos se hayan revisado.** Los scripts 41–46 preservan las salidas ya existentes y no deben repetirse sobre el proyecto validado. El código 41 es la etapa de entrenamiento y requiere la base original completa; los códigos posteriores reutilizan sus salidas. Este ZIP contiene productos pequeños para revisión, pero no la base original, `41_scores_pca.npy`, pesos entrenados ni archivos de asignación de cientos de miles de filas. Por tanto, el ZIP por sí solo no permite ejecutar toda la cadena. El archivo `evidencia/41_metricas_48_mapas.csv` reúne las métricas JSON de los 48 mapas para una inspección rápida.

## Alcance de la inferencia

Las frecuencias se comparan sobre SOM Historical fijos. Los IDs de nodos de SOM independientes o de mallas distintas no son equivalentes. El acuerdo 5/5 cuenta signos, no constituye una prueba inferencial por nodo. Los intervalos del código 46 cubren la sensibilidad al remuestreo de años de las cinco simulaciones disponibles, con PCA/SOM fijos; no cuantifican toda la incertidumbre del clima futuro ni demuestran atribución.

La unidad de `windspeed` y la convención desde/hacia de las direcciones no se pudieron confirmar en metadatos originales. No asignar esas unidades o sentidos al interpretar los prototipos.

`MANIFIESTO_SHA256.json` permite verificar la integridad de los archivos incluidos. Los archivos bajo `evidencia/` preservan su ruta de origen relativa al proyecto.

`antecedentes_exploratorios/` conserva las trece tablas que estaban en la carpeta `datos` del Overleaf y dos guías bilingües anteriores. Se incluyen como respaldo para la revisión, no como resultados principales del experimento 41–46. `herramientas_figuras_ingles/` conserva los dos scripts auxiliares que estaban en la carpeta antigua de códigos para figuras en inglés.
