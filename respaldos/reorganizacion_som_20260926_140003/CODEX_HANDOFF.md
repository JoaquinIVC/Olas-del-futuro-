# CODEX_HANDOFF.md
## Traspaso de contexto desde ChatGPT a Codex

Fecha de traspaso: septiembre de 2026.

Este archivo resume el trabajo ya realizado para poder continuar en Codex sin reconstruir el proyecto desde cero.

---

# 1. Objetivo actual del proyecto

El proyecto aplica Self-Organizing Maps (SOM) para clasificar estados meteo-oceanográficos multivariados de oleaje y viento en un punto offshore representativo de la Región de Valparaíso.

El trabajo evolucionó desde pruebas pequeñas de clustering hacia una metodología SOM global aplicada a la base completa.

El Hito 1 quedó enfocado en:
1. Datos de entrada.
2. Preprocesamiento.
3. PCA.
4. Entrenamiento y primera interpretación del SOM.

La profesora guía indicó que después del Hito 1 se debe profundizar en:
- frecuencia de estados,
- comparación Historical / Mid / End,
- interpretación en términos de cambio climático,
- análisis por modelo,
- acuerdo multimodelo,
- persistencia,
- agregaciones anual/mensual,
- y posteriormente interpretación de extremos/regímenes con apoyo bibliográfico.

---

# 2. Base de datos definitiva

Archivo:
`database oleaje viento valparaiso.csv`

Total:
- 876.560 registros.
- 876.551 utilizables.
- 9 excluidos por Hm0 faltante.

Modelos:
1. Access1.0
2. CMCC-CM
3. EC-EARTH
4. MIROC5
5. MRI-CGCM3

Escenarios:
- Historical: 1985–2004
- Mid RCP8.5: 2026–2045
- End RCP8.5: 2081–2100

Resolución temporal:
- 3 horas.

Los cinco modelos aportan aproximadamente el mismo número de registros.

---

# 3. Variables

Variables físicas:
- Hm0 [m]
- Tpeak [s]
- PWD [N]
- MWD [N]
- Tz [s]
- Tm10 [s]
- Tm01 [s]
- windspeed
- winddir

PWD, MWD y winddir son circulares y se convirtieron a seno/coseno.

Resultado:
- 9 variables físicas
- 12 dimensiones matemáticas:
  - 6 escalares
  - 6 componentes seno/coseno

---

# 4. Preprocesamiento final

Secuencia:
1. Eliminar únicamente los 9 registros con Hm0 faltante.
2. Convertir PWD/MWD/winddir a seno y coseno.
3. Estandarizar todas las dimensiones.
4. Multiplicar las componentes direccionales estandarizadas por `1/sqrt(2)`.

Motivo de `1/sqrt(2)`:
una dirección física se representa mediante dos dimensiones matemáticas. La ponderación reduce el doble peso nominal introducido por seno/coseno.

No afirmar que esta ponderación iguala la importancia física de las variables ni que reproduce exactamente una distancia circular.

---

# 5. Correlación y PCA

Código 25:
diagnóstico de correlaciones.

Correlaciones principales:
- Tz–Tm01 = 0.9757
- Tm10–Tm01 = 0.9442
- Tz–Tm10 = 0.8614

Esto motivó usar PCA en lugar de eliminar variables de período de forma arbitraria.

Código 27:
PCA ponderado final.

Varianza:
- PC1: 39.53 %
- PC2: 18.21 %
- PC3: 14.05 %
- PC4: 10.10 %
- PC5: 5.46 %
- PC6: 4.25 %
- PC7: 2.73 %
- PC8: 2.08 %

Acumulada PC1–PC8:
96.40 %

Se conservaron 8 PCs al superar el umbral de trabajo del 95 %.

Interpretación resumida:
- PC1: principalmente Tm01, Tz, Tm10.
- PC2/PC3: Hm0, windspeed y componentes direccionales.
- PC4: fuerte Tpeak.
- PC5: estructura de dirección del viento.

El SOM se entrenó con los scores PCA sin whitening/reestandarización posterior.

---

# 6. Validación de malla

Código 29.

Evaluadas:
- 5×5 = 25 nodos
- 7×7 = 49 nodos
- 10×10 = 100 nodos

Resultados:
| Malla | QE | TE | Nodos vacíos | Ocupación máx. |
|---|---:|---:|---:|---:|
| 5×5 | 1.583845 | 0.107930 | 0 | 5.870 % |
| 7×7 | 1.505137 | 0.049562 | 0 | 4.704 % |
| 10×10 | 1.445573 | 0.032880 | 0 | 2.604 % |

Se seleccionó 10×10 porque tuvo simultáneamente el menor QE y TE entre las alternativas evaluadas y ningún nodo vacío.

No afirmar que 10×10 es el óptimo matemático universal.

---

# 7. SOM final

Código 30.

Matriz PCA:
876.551 × 8.

SOM:
10×10 × 8.

Todos los registros válidos tienen BMU.

Todos los 100 nodos quedaron ocupados.

Archivos principales:
- `30_prototipos_SOM_definitivo.csv`
- `30_asignacion_SOM_definitivo.csv`
- `30_frecuencia_escenarios.csv`
- `30_cambios_escenarios.csv`
- `30_cambios_por_modelo.csv`
- `30_resumen_resultados.txt`

Cambios End – Historical del ensamble/global:

Mayores aumentos:
- Nodo 71: +0.507802 pp
- Nodo 61: +0.425320 pp
- Nodo 5: +0.421516 pp
- Nodo 4: +0.398168 pp
- Nodo 3: +0.395418 pp

Mayores disminuciones:
- Nodo 100: −0.858947 pp
- Nodo 80: −0.710064 pp
- Nodo 99: −0.664206 pp
- Nodo 70: −0.640574 pp
- Nodo 98: −0.524885 pp

Interpretación:
hay redistribución de frecuencias entre estados; no un cambio uniforme hacia mayor o menor energía.

---

# 8. Reconstrucción temporal

Código 31.

Registros:
876.551.

Períodos continuos:
392.497.

Persistencia por escenario:
- Historical:
  - media 6.720216 h
  - mediana 6 h
  - máximo 126 h
- Mid:
  - media 6.709797 h
  - mediana 6 h
  - máximo 201 h
- End:
  - media 6.669609 h
  - mediana 6 h
  - máximo 108 h

Interpretación:
la persistencia típica cambia poco entre escenarios.

Ejemplo importante:
- MRI-CGCM3, Mid, nodo 1:
  - 201 h representadas
  - Hm0 medio ≈ 2.28 m
  - Hm0 máximo ≈ 2.60 m

Comparación:
- Access1.0 Historical, nodo 100:
  - 114 h
  - Hm0 medio ≈ 4.22 m
  - Hm0 máximo ≈ 4.79 m

Conclusión:
persistencia ≠ intensidad.

Archivos:
- `31_periodos_continuos_SOM.csv`
- `31_persistencia_modelo_nodo.csv`
- `31_frecuencia_anual_nodos.csv`
- `31_cambio_frecuencia_ensamble.csv`

---

# 9. Cierre del Hito 1

Código 32:
`32_figuras_entrega_SOM.py`

No reentrena SOM.

Genera:
- `32_U_Matrix_SOM.png`
- `32_mapa_nodos_Hm0.png`
- `32_nodos_interpretacion.csv`

La profesora pidió que el Hito 1 terminara en una primera aplicación clara del SOM:
- PCA ya realizado.
- SOM aplicado.
- malla mostrada.
- U-Matrix mostrada e interpretada.

Concepto aclarado por la profesora:
tener un único punto espacial no significa tener un único nodo SOM.

---

# 10. Documentos generados

Se han creado, entre otros:
- `Cierre_Hito_1_SOM_Valparaiso.docx`
- proyecto Overleaf del Hito 1
- presentación `Presentacion_Cierre_Hito_1_SOM_Valparaiso.pptx`

El documento Overleaf fue reestructurado usando literatura SOM como referencia para la forma de presentar:
- datos,
- preprocesamiento,
- PCA,
- SOM,
- mapas de prototipos,
- U-Matrix,
- interpretación física.

---

# 11. Referencia metodológica principal

Camus, P., Cofiño, A. S., Mendez, F. J., & Medina, R. (2011).
Multivariate Wave Climate Using Self-Organizing Maps.
Journal of Atmospheric and Oceanic Technology.
DOI 10.1175/JTECH-D-11-00027.1

Importante:
- Es inspiración/adaptación.
- No es réplica exacta.
- No se implementó MDA.
- PCA en este proyecto se justificó por la redundancia observada.
- `1/sqrt(2)` para direcciones es una decisión de adaptación.

---

# 12. Qué pidió la profesora después del Hito 1

La pregunta central que planteó fue:
**¿Qué representan los mapas SOM en términos de cambio climático?**

La respuesta de trabajo:
los mapas SOM representan estados meteo-oceanográficos. El cambio climático se estudia comparando cómo cambia la frecuencia/ocurrencia de esos mismos estados entre Historical, Mid y End.

La profesora pidió avanzar en:
1. Aplicación/comparación por modelo climático y escenario.
2. Comparar mapas.
3. Interpretar cambios.
4. Mostrar mapas, no quedarse solo con tablas.
5. Profundizar posteriormente en frecuencia, persistencia, ensamble y agregaciones anual/mensual.

---

# 13. Decisión metodológica para la comparación climática

NO entrenar por ahora un SOM independiente para cada escenario.

Motivo:
si se entrena un SOM independiente en Historical, Mid y End, el nodo 71 de Historical no necesariamente significa lo mismo que el nodo 71 de End.

Usar el SOM global común permite comparar exactamente el mismo prototipo/estado entre escenarios.

Sí se debe desagregar la frecuencia del SOM común por:
- modelo
- escenario

Luego comparar:
- Mid − Historical
- End − Historical

---

# 14. Próximo código: 33

La actividad siguiente quedó definida como:

`codigos/33_mapas_cambio_climatico_SOM.py`

Objetivo:
usar `30_asignacion_SOM_definitivo.csv` SIN reentrenar el SOM.

Debe producir:

## Frecuencias por modelo y escenario
Para cada uno de los 5 modelos:
- mapa Historical
- mapa Mid
- mapa End

## Diferencias
Para cada modelo:
- Mid − Historical
- End − Historical

Unidad:
puntos porcentuales de frecuencia de cada nodo.

## Ensamble
Promediar el cambio de frecuencia de los cinco modelos por nodo.

## Acuerdo multimodelo
Para cada nodo contar:
- cuántos de los 5 modelos muestran aumento
- cuántos muestran disminución

Resultado importante deseado:
poder distinguir entre:
- señal consistente entre modelos,
- y cambio del ensamble con baja concordancia.

Archivos previstos:
- `33_frecuencia_modelo_escenario.csv`
- `33_cambios_por_modelo.csv`
- `33_ensemble_cambios.csv`
- `33_acuerdo_multimodelo.csv`
- mapas PNG por modelo
- `33_ensemble_cambio_climatico.png`
- `33_acuerdo_multimodelo_End.png`

Después del código 33:
1. interpretar físicamente los nodos con mayor cambio y mayor acuerdo;
2. revisar persistencia por modelo/escenario;
3. analizar variación anual/mensual;
4. actualizar informe y Overleaf;
5. luego estudiar extremos/regímenes con criterios externos y bibliografía.

---

# 15. Cautelas metodológicas

- No llamar a nodos “marejada”, “tormenta” o “swell” sin criterio físico externo.
- No usar una observación extrema aislada como evidencia de tendencia climática.
- No confundir frecuencia con intensidad.
- No confundir persistencia con intensidad.
- No comparar QE entre espacios/dimensiones diferentes.
- No asumir que menor QE siempre justifica una malla más grande; la decisión 10×10 también consideró TE y ocupación.
- Los cambios pooled/globales deben complementarse con desagregación por modelo.
- El ensamble debe acompañarse de acuerdo/dispersión entre modelos.
- Las direcciones deben tratarse como circulares.
- Mantener la numeración de nodos estable para comparaciones.
- No rehacer PCA ni SOM si no es necesario.

---

# 16. Preferencias de trabajo

El usuario quiere entender qué se está haciendo.

Al proponer un código:
1. explicar qué pregunta responde;
2. explicar qué archivos usa;
3. explicar qué genera;
4. mantener el código simple;
5. después pedir que ejecute y comparta terminal/archivos;
6. analizar resultados antes de pasar a la siguiente etapa.

Evitar generar muchos scripts sin cerrar/interpetar el anterior.

---

# 17. Prompt recomendado para iniciar Codex

Después de abrir la carpeta del proyecto en Codex, usar:

> Lee `AGENTS.md` y `CODEX_HANDOFF.md` completos antes de modificar nada. Este proyecto viene de un trabajo previo ya validado. Quiero continuar exactamente desde el estado descrito ahí, sin rehacer PCA ni el SOM global. Primero revisa qué archivos de los códigos 27, 29, 30, 31 y 32 existen realmente en la carpeta y confirma que están los productos necesarios para construir el código 33. Luego ayúdame a implementar y ejecutar el análisis de cambio climático por modelo/escenario y acuerdo multimodelo descrito en la sección 14. Antes de cambiar archivos, explícame brevemente qué vas a hacer.
