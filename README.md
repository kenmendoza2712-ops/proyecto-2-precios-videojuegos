# Proyecto 2 - Precios de videojuegos indie

Proyecto individual de BIS08, Estructuras de Datos. El objetivo es comparar los precios de los 15 videojuegos nominados a Mejor Juego Independiente en The Game Awards de 2022 a 2024. Todos los precios se expresan en USD y corresponden a la fecha de la consulta.

## Como funciona

1. **Lee el catalogo.** `pipeline.py` consulta `datos/catalogo.sqlite` para obtener las nominaciones, los ganadores y los identificadores de Steam. Usa `JOIN` para relacionar las tablas y `GROUP BY` para contar las nominaciones por edicion.
2. **Consulta los precios.** El programa solicita a CheapShark el precio minimo de cada juego por Steam App ID y convierte las respuestas JSON en una tabla de pandas.
3. **Cruza y limpia los datos.** Une las dos fuentes por Steam App ID, valida los precios y conserva los juegos sin precio detectado. Para cada juego con precio calcula la diferencia frente a la mediana de su edicion.
4. **Guarda los resultados.** Exporta el conjunto de datos combinado a un CSV con una fila por nominacion.
5. **Genera el informe.** `reporte.py` responde tres preguntas con tablas y graficos sobre los precios extremos, las medianas por edicion y el precio de los ganadores frente a sus respectivas medianas.

## Fuentes de datos

- **The Game Awards.** Nominaciones y ganadores guardados en la base SQLite incluida. [Edicion 2022](https://thegameawards.com/rewind/year-2022), [lista de 2022](https://awardlists.com/games/game-awards/2022), [edicion 2023](https://thegameawards.com/rewind/year-2023), [lista de 2023](https://store.epicgames.com/news/the-game-awards-2023-the-winners-the-news-the-games?lang=en-US), [edicion 2024](https://thegameawards.com/rewind/year-2024) y [lista de 2024](https://www.famitsu.com/article/202412/27347?page=1).
- **CheapShark.** La API devuelve el precio minimo registrado entre las tiendas de PC que consulta para cada Steam App ID. [Documentacion de CheapShark](https://apidocs.cheapshark.com/).

## Instalacion y ejecucion

Necesitas **Python 3.12 o posterior** y conexion a internet para instalar las dependencias y consultar CheapShark. Abre una terminal en la carpeta que contiene `pipeline.py` y `requirements.txt`. La base de datos ya esta incluida y Python trae el modulo `sqlite3`.

### Windows

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe pipeline.py
```

Si tu instalacion reconoce `python` como comando, puedes usar `python -m venv .venv` en el primer paso. En VS Code, elige el Python de `.venv` con **Python: Select Interpreter** antes de ejecutar `pipeline.py`.

### macOS y Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python pipeline.py
```

## Resultados

Cada ejecucion consulta CheapShark en vivo y guarda los resultados en `resultados/`. Los precios pueden cambiar con el tiempo. Para conservar intactos los resultados incluidos y guardar una prueba en otra carpeta, agrega `--salida resultados-demo` al comando que ejecuta `pipeline.py`.

- [Informe con las tres preguntas, las conclusiones y los graficos](resultados/informe.md)
- [CSV con los precios y las medianas](resultados/juegos_precios.csv)
