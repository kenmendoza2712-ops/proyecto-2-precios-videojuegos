"""Pieza 5. Analiza el conjunto combinado y genera un informe Markdown."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["axes.unicode_minus"] = False

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch


AZUL = "#22686e"
DORADO = "#b46b1e"


def usd(valor):
    return "Sin dato" if pd.isna(valor) else f"USD {valor:.2f}"


def guardar(figura, eje, archivo, cuadricula):
    eje.grid(axis=cuadricula, color="#dce5e5", linewidth=0.8)
    eje.set_axisbelow(True)
    eje.spines[["top", "right"]].set_visible(False)
    figura.savefig(archivo, dpi=155, bbox_inches="tight", facecolor="white")
    plt.close(figura)


def grafico_precios(validos, carpeta):
    datos = validos.sort_values(["precio_minimo_usd", "titulo"], ascending=[False, True])
    figura, eje = plt.subplots(figsize=(8.5, max(3, len(datos) * 0.38 + 0.8)), layout="constrained")
    etiquetas = datos["titulo"] + " (" + datos["edicion"].astype(str) + ")"
    colores = datos["ganador"].map({0: AZUL, 1: DORADO})
    barras = eje.barh(etiquetas, datos["precio_minimo_usd"], color=colores)
    eje.bar_label(barras, fmt="%.2f", padding=4, fontsize=8)
    eje.set_xlim(0, max(1, datos["precio_minimo_usd"].max() * 1.2))
    eje.set(title="Precio minimo por juego nominado", xlabel="Precio minimo (USD)", ylabel="Juego y edicion")
    eje.legend(handles=[Patch(color=AZUL, label="Otro nominado"), Patch(color=DORADO, label="Ganador")])
    guardar(figura, eje, carpeta / "01_precios_por_juego.png", "x")


def grafico_ediciones(datos, carpeta):
    ediciones = list(datos.groupby("edicion", sort=True))
    precios = [grupo["precio_minimo_usd"].dropna() for _, grupo in ediciones]
    figura, eje = plt.subplots(figsize=(7.4, 4.3), layout="constrained")
    eje.boxplot(
        [serie for serie in precios if not serie.empty],
        positions=[i for i, serie in enumerate(precios, start=1) if not serie.empty],
        widths=0.38,
        patch_artist=True,
        boxprops={"facecolor": "#d2ebeb", "edgecolor": AZUL},
        medianprops={"color": "#102f34", "linewidth": 2},
    )
    eje.set_xticks(
        range(1, len(ediciones) + 1),
        [f"{edicion}\n{len(serie)}/{len(grupo)} precios" for (edicion, grupo), serie in zip(ediciones, precios)],
    )
    eje.set(title="Distribucion del precio por edicion", xlabel="Edicion de The Game Awards", ylabel="Precio minimo (USD)")
    guardar(figura, eje, carpeta / "02_distribucion_por_edicion.png", "y")


def grafico_ganadores(ganadores, carpeta):
    valores = ganadores["diferencia_mediana_edicion_usd"]
    posiciones = list(range(len(ganadores)))
    etiquetas = ganadores["edicion"].astype(str) + " - " + ganadores["titulo"]
    figura, eje = plt.subplots(figsize=(7.4, 3.5), layout="constrained")
    eje.axvline(0, color="#4d5b5e", linewidth=1.1)
    limite = max(1, valores.abs().fillna(0).max()) * 1.35
    for posicion, valor in zip(posiciones, valores):
        if pd.isna(valor):
            eje.annotate("Sin precio", (0, posicion), xytext=(8, 0), textcoords="offset points", va="center")
            continue
        color = AZUL if valor <= 0 else DORADO
        eje.hlines(posicion, 0, valor, color=color, linewidth=2)
        eje.scatter(valor, posicion, color=color, s=50, zorder=3)
    eje.set_xlim(-limite, limite)
    eje.set_ylim(-0.6, len(ganadores) - 0.4)
    eje.set_yticks(posiciones, etiquetas)
    eje.set(title="Precio de cada ganador frente a su edicion", xlabel="Ganador menos mediana de su edicion (USD)", ylabel="Juego ganador")
    guardar(figura, eje, carpeta / "03_ganadores_vs_mediana.png", "x")


def generar_informe(datos: pd.DataFrame, fecha, carpeta: Path):
    validos = datos.dropna(subset=["precio_minimo_usd"])
    resumen = datos.groupby("edicion")["precio_minimo_usd"].agg(["size", "count", "median"])
    ganadores = datos.loc[datos["ganador"].eq(1)]
    graficos = [grafico_precios, grafico_ediciones, grafico_ganadores]
    for grafico, tabla in zip(graficos, [validos, datos, ganadores]):
        grafico(tabla, carpeta)

    minimo = validos["precio_minimo_usd"].min()
    maximo = validos["precio_minimo_usd"].max()
    baratos = ", ".join(validos.loc[validos["precio_minimo_usd"].eq(minimo), "titulo"])
    caros = ", ".join(validos.loc[validos["precio_minimo_usd"].eq(maximo), "titulo"])
    mediana_menor = resumen["median"].min()
    ediciones_menores = ", ".join(str(edicion) for edicion in resumen.index[resumen["median"].eq(mediana_menor)])
    diferencias = ganadores["diferencia_mediana_edicion_usd"].dropna()
    ediciones_md = "\n".join(
        f"| {edicion} | {fila['count']:.0f}/{fila['size']:.0f} | {usd(fila['median'])} |"
        for edicion, fila in resumen.iterrows()
    )
    ganadores_md = "\n".join(
        f"| {fila.edicion} | {fila.titulo} | {usd(fila.precio_minimo_usd)} | "
        f"{usd(fila.mediana_edicion_usd)} | {usd(fila.diferencia_mediana_edicion_usd)} |"
        for fila in ganadores.itertuples(index=False)
    )
    texto = f"""# Cuanto cuestan los juegos indie nominados a The Game Awards?

- **Modalidad** Trabajo individual.
- **Categoria** Mejor Juego Independiente, ediciones 2022-2024.
- **Consulta de precios** {fecha.strftime('%d/%m/%Y, %H:%M:%S UTC%z')}.
- **Cobertura** {len(validos)} de {len(datos)} nominaciones con precio valido.

Combine las nominaciones y los ganadores registrados en SQLite con el menor precio vigente que CheapShark devolvio para cada Steam App ID. El identificador permite unir las dos fuentes aunque cada una escriba los titulos de forma diferente. Los precios corresponden a la fecha de consulta y las nominaciones se agrupan por edicion del premio.

## 1. Que nominados tenian el precio minimo mas bajo y mas alto?

El precio mas bajo fue **{usd(minimo)}** ({baratos}) y el mas alto fue **{usd(maximo)}** ({caros}). La diferencia entre los extremos fue de **{usd(maximo - minimo)}**.

![Barras horizontales con el menor precio en USD de cada juego nominado](01_precios_por_juego.png)

## 2. Que edicion tenia la mediana de precios mas baja?

En **{ediciones_menores}** se observo la menor mediana, de **{usd(mediana_menor)}**. La mediana representa el punto central de los precios de cada grupo. En el grafico, la linea oscura dentro de cada caja marca ese valor.

| Edicion | Nominaciones con precio | Mediana |
| --- | ---: | ---: |
{ediciones_md}

![Diagramas de caja de los precios por edicion del premio](02_distribucion_por_edicion.png)

## 3. Los ganadores estaban por encima o por debajo de la mediana de su edicion?

Compare **{len(diferencias)} de {len(ganadores)}** ganadores. El recuento fue de **{diferencias.lt(0).sum()}** por debajo de la mediana, **{diferencias.eq(0).sum()}** justo en la mediana y **{diferencias.gt(0).sum()}** por encima. La diferencia se calcula restando la mediana de los nominados con precio de esa edicion al precio del ganador.

| Edicion | Ganador | Precio minimo | Mediana de la edicion | Diferencia |
| --- | --- | ---: | ---: | ---: |
{ganadores_md}

![Diferencia en USD entre el precio de cada ganador y la mediana de su edicion](03_ganadores_vs_mediana.png)

## Alcance

La comparacion cubre tres ediciones y una sola consulta de precios. CheapShark compara las tiendas de PC que tiene indexadas y expresa sus precios en USD. El pais, la fecha y el fin de una oferta pueden cambiar el precio disponible. Para estudiar como evolucionaron los precios harian falta varias consultas en fechas distintas.

El README del proyecto documenta la procedencia de los datos. El [CSV combinado](juegos_precios.csv) contiene los datos que respaldan el informe.

## Declaracion de uso de IA

Prepare el informe final a partir de los resultados del proyecto y ejecute pruebas en Python para comprobar el funcionamiento del codigo. En la prueba con la captura guardada de CheapShark, el programa completo las cinco etapas y proceso 15 nominaciones. Con Codex trabaje la estructura del proyecto y recibi apoyo para implementar el pipeline y preparar un borrador del informe.
"""
    (carpeta / "informe.md").write_text(texto, encoding="utf-8", newline="\n")
