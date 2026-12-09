"""Flujo de nominaciones de The Game Awards y precios de CheapShark."""

import argparse
import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from reporte import generar_informe


RAIZ = Path(__file__).resolve().parent
BASE = RAIZ / "datos" / "catalogo.sqlite"
URL_API = "https://www.cheapshark.com/api/1.0/games"


def extraer_sql(ruta):
    """Pieza 1. Lee el catalogo y comprueba la cobertura de las ediciones."""
    with closing(sqlite3.connect(f"{ruta.resolve().as_uri()}?mode=ro", uri=True)) as conexion:
        juegos = pd.read_sql_query(
            """
            SELECT n.edicion, j.steam_app_id, trim(j.titulo) AS titulo, n.ganador
            FROM nominaciones AS n
            JOIN juegos AS j ON j.steam_app_id = n.steam_app_id
            ORDER BY n.edicion, j.titulo
            """,
            conexion,
        )
        resumen = pd.read_sql_query(
            """
            SELECT edicion, COUNT(*) AS nominaciones, SUM(ganador) AS ganadores
            FROM nominaciones
            GROUP BY edicion
            ORDER BY edicion
            """,
            conexion,
        )
    if juegos.empty or len(juegos) != resumen["nominaciones"].sum():
        raise ValueError("El catalogo SQLite esta vacio o tiene referencias incompletas.")
    if juegos["titulo"].eq("").any() or not resumen["ganadores"].eq(1).all():
        raise ValueError("Cada juego requiere titulo y cada edicion requiere un ganador.")
    return juegos, resumen


def extraer_api(ids):
    """Pieza 2. Consulta cada Steam App ID y conserva el JSON recibido."""
    reintentos = Retry(
        total=2,
        backoff_factor=0.6,
        allowed_methods={"GET"},
        status_forcelist=(500, 502, 503, 504),
        respect_retry_after_header=False,
    )
    respuestas = {}
    with requests.Session() as sesion:
        sesion.headers["User-Agent"] = "BIS08-IndiePrecios/1.0 (proyecto academico)"
        sesion.mount("https://", HTTPAdapter(max_retries=reintentos))
        for app_id in ids:
            try:
                respuesta = sesion.get(URL_API, params={"steamAppID": app_id}, timeout=(5, 10))
                respuesta.raise_for_status()
                datos = respuesta.json()
            except requests.RequestException as error:
                raise ValueError(f"Fallo la consulta a CheapShark para Steam App ID {app_id}: {error}") from error
            respuestas[str(app_id)] = datos
    return {
        "fuente": URL_API,
        "consultado_en": datetime.now(ZoneInfo("America/Costa_Rica")).isoformat(timespec="seconds"),
        "respuestas": respuestas,
    }


def precios_a_dataframe(captura, ids):
    """Normaliza la respuesta de la API a una fila por Steam App ID."""
    if not isinstance(captura, dict) or captura.get("fuente") != URL_API:
        raise ValueError("La captura debe corresponder al endpoint de CheapShark utilizado.")
    respuestas = captura.get("respuestas")
    if not isinstance(respuestas, dict) or not isinstance(captura.get("consultado_en"), str):
        raise ValueError("La captura de CheapShark esta incompleta.")
    fecha = datetime.fromisoformat(captura["consultado_en"])
    if fecha.utcoffset() is None:
        raise ValueError("La fecha de consulta debe incluir su zona horaria.")

    filas = []
    for app_id in ids:
        juegos = respuestas.get(str(app_id))
        if not isinstance(juegos, list) or any(not isinstance(juego, dict) for juego in juegos):
            raise ValueError(f"Se esperaba una lista JSON de juegos para Steam App ID {app_id}.")
        exactos = [juego for juego in juegos if str(juego.get("steamAppID", "")).strip() == str(app_id)]
        if not exactos:
            filas.append((app_id, None))
        for juego in exactos:
            precio = juego.get("cheapest")
            filas.append((app_id, precio if isinstance(precio, (str, int, float)) and not isinstance(precio, bool) else None))
    return pd.DataFrame(filas, columns=["steam_app_id", "precio_minimo_usd"]), fecha


def combinar_y_limpiar(juegos, precios, fecha):
    """Pieza 3. Une por Steam App ID y calcula la diferencia frente a cada edicion."""
    precios = precios.copy()
    valor = pd.to_numeric(precios["precio_minimo_usd"], errors="coerce")
    precios["precio_minimo_usd"] = valor.where(valor.ge(0) & valor.lt(float("inf"))).round(2)
    # Si la API repite un App ID, se conserva su menor precio valido.
    precios = precios.groupby("steam_app_id", as_index=False)["precio_minimo_usd"].min()
    if juegos.duplicated(["edicion", "steam_app_id"]).any():
        raise ValueError("El catalogo tiene nominaciones duplicadas.")
    datos = juegos.merge(precios, on="steam_app_id", how="left", validate="many_to_one")
    datos["mediana_edicion_usd"] = datos.groupby("edicion")["precio_minimo_usd"].transform("median")
    datos["diferencia_mediana_edicion_usd"] = (
        datos["precio_minimo_usd"] - datos["mediana_edicion_usd"]
    ).round(3)
    datos["consultado_en"] = fecha.isoformat(timespec="seconds")
    return datos.sort_values(["edicion", "titulo"], ignore_index=True)


def cargar_csv(datos, ruta):
    """Pieza 4. Persiste el conjunto combinado, incluidos los precios faltantes."""
    datos.to_csv(ruta, index=False, encoding="utf-8", na_rep="")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sin-internet", type=Path, metavar="CAPTURA", help="lee una captura local de CheapShark")
    parser.add_argument("--salida", type=Path, default=RAIZ / "resultados", help="carpeta de resultados")
    parser.add_argument("--guardar-captura", type=Path, help="guarda las respuestas de una consulta en vivo")
    args = parser.parse_args()
    if args.sin_internet and args.guardar_captura:
        parser.error("--guardar-captura requiere una consulta en vivo.")

    try:
        juegos, resumen = extraer_sql(BASE)
        print(f"1/5 SQLite: {len(juegos)} nominaciones en {len(resumen)} ediciones.", flush=True)
        ids = juegos["steam_app_id"].unique().tolist()
        captura = (
            json.loads(args.sin_internet.read_text(encoding="utf-8"))
            if args.sin_internet
            else extraer_api(ids)
        )
        precios, fecha = precios_a_dataframe(captura, ids)
        modo = "captura guardada" if args.sin_internet else "consulta en vivo"
        print(f"2/5 CheapShark: {modo}, {fecha.isoformat(timespec='seconds')}.", flush=True)
        datos = combinar_y_limpiar(juegos, precios, fecha)
        con_precio = datos["precio_minimo_usd"].count()
        if not con_precio:
            raise ValueError("CheapShark no devolvio ningun precio valido para el catalogo.")
        print(f"3/5 Cruce: {con_precio}/{len(datos)} nominaciones con precio.", flush=True)

        args.salida.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=args.salida.parent) as temporal:
            carpeta = Path(temporal)
            cargar_csv(datos, carpeta / "juegos_precios.csv")
            generar_informe(datos, fecha, carpeta)
            args.salida.mkdir(exist_ok=True)
            for archivo in sorted(carpeta.iterdir(), key=lambda ruta: ruta.suffix == ".md"):
                archivo.replace(args.salida / archivo.name)

        if args.guardar_captura:
            args.guardar_captura.parent.mkdir(parents=True, exist_ok=True)
            args.guardar_captura.write_text(json.dumps(captura, indent=2) + "\n", encoding="ascii")
        print(f"4/5 CSV: {args.salida / 'juegos_precios.csv'}")
        print(f"5/5 Informe y graficos: {args.salida / 'informe.md'}")
    except (OSError, sqlite3.Error, pd.errors.DatabaseError, ValueError) as error:
        parser.exit(1, f"Error del pipeline: {error}\n")


if __name__ == "__main__":
    main()
