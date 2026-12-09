# Cuanto cuestan los juegos indie nominados a The Game Awards?

- **Modalidad** Trabajo individual.
- **Categoria** Mejor Juego Independiente, ediciones 2022-2024.
- **Consulta de precios** 08/12/2026, 18:53:22 UTC-0600.
- **Cobertura** 15 de 15 nominaciones con precio valido.

Combine las nominaciones y los ganadores registrados en SQLite con el menor precio vigente que CheapShark devolvio para cada Steam App ID. El identificador permite unir las dos fuentes aunque cada una escriba los titulos de forma diferente. Los precios corresponden a la fecha de consulta y las nominaciones se agrupan por edicion del premio.

## 1. Que nominados tenian el precio minimo mas bajo y mas alto?

El precio mas bajo fue **USD 7.99** (Neva) y el mas alto fue **USD 33.14** (Sifu). La diferencia entre los extremos fue de **USD 25.15**.

![Barras horizontales con el menor precio en USD de cada juego nominado](01_precios_por_juego.png)

## 2. Que edicion tenia la mediana de precios mas baja?

En **2024** se observo la menor mediana, de **USD 11.99**. La mediana representa el punto central de los precios de cada grupo. En el grafico, la linea oscura dentro de cada caja marca ese valor.

| Edicion | Nominaciones con precio | Mediana |
| --- | ---: | ---: |
| 2022 | 5/5 | USD 20.99 |
| 2023 | 5/5 | USD 17.49 |
| 2024 | 5/5 | USD 11.99 |

![Diagramas de caja de los precios por edicion del premio](02_distribucion_por_edicion.png)

## 3. Los ganadores estaban por encima o por debajo de la mediana de su edicion?

Compare **3 de 3** ganadores. El recuento fue de **0** por debajo de la mediana, **2** justo en la mediana y **1** por encima. La diferencia se calcula restando la mediana de los nominados con precio de esa edicion al precio del ganador.

| Edicion | Ganador | Precio minimo | Mediana de la edicion | Diferencia |
| --- | --- | ---: | ---: | ---: |
| 2022 | Stray | USD 22.29 | USD 20.99 | USD 1.30 |
| 2023 | Sea of Stars | USD 17.49 | USD 17.49 | USD 0.00 |
| 2024 | Balatro | USD 11.99 | USD 11.99 | USD 0.00 |

![Diferencia en USD entre el precio de cada ganador y la mediana de su edicion](03_ganadores_vs_mediana.png)

## Alcance

La comparacion cubre tres ediciones y una sola consulta de precios. CheapShark compara las tiendas de PC que tiene indexadas y expresa sus precios en USD. El pais, la fecha y el fin de una oferta pueden cambiar el precio disponible. Para estudiar como evolucionaron los precios harian falta varias consultas en fechas distintas.

El README del proyecto documenta la procedencia de los datos. El [CSV combinado](juegos_precios.csv) contiene los datos que respaldan el informe.

## Declaracion de uso de IA

Prepare el informe final a partir de los resultados del proyecto y ejecute pruebas en Python para comprobar el funcionamiento del codigo. En la prueba con la captura guardada de CheapShark, el programa completo las cinco etapas y proceso 15 nominaciones. Con Codex trabaje la estructura del proyecto y recibi apoyo para implementar el pipeline y preparar un borrador del informe.
