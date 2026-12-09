# Cuanto cuestan los juegos indie nominados a The Game Awards?

Proyecto 2 de BIS08, Estructuras de Datos. **Modalidad individual.** El pipeline reune los 15 titulos nominados a **Mejor Juego Independiente** en las ediciones 2022, 2023 y 2024 de The Game Awards y consulta cuanto costaba cada uno, en dolares, en el momento de la extraccion.

El [informe con las tres preguntas y sus graficos](resultados/informe.md) se puede leer directamente. El [CSV combinado](resultados/juegos_precios.csv) incluye una fila por nominacion.

## Estructura del flujo

| Etapa | Donde verla | Que hace |
| --- | --- | --- |
| 1. Extraer de SQL | `extraer_sql()` en `pipeline.py` | Lee los juegos y sus nominaciones de SQLite con `JOIN`. Una segunda consulta usa `GROUP BY` para comprobar cuantas nominaciones y ganadores hay por edicion. Ambas devuelven DataFrames de pandas. |
| 2. Extraer de una API | `extraer_api()` y `precios_a_dataframe()` en `pipeline.py` | Hace un `GET` con `requests` por cada Steam App ID, interpreta la respuesta JSON y convierte los registros de precios a un DataFrame. |
| 3. Transformar | `combinar_y_limpiar()` en `pipeline.py` | Limpia los precios, elimina duplicidades de la API y une ambas fuentes. Calcula la mediana de cada edicion y la distancia entre el precio de cada juego y esa mediana. |
| 4. Cargar | `cargar_csv()` en `pipeline.py` | Guarda los datos combinados en `resultados/juegos_precios.csv`. Se puede abrir con Excel o cualquier lector de CSV. |
| 5. Analizar y reportar | `generar_informe()` en `reporte.py` | Calcula las respuestas a las tres preguntas y genera un informe en Markdown y tres graficos PNG. |

## Fuentes

- **Nominaciones y ganadores.** La base `datos/catalogo.sqlite` contiene las tablas `juegos`, `ediciones` y `nominaciones`. Las paginas de cada edicion y sus listados documentan que juegos estan incluidos y quien gano. [The Game Awards 2022](https://thegameawards.com/rewind/year-2022), [lista de 2022](https://awardlists.com/games/game-awards/2022), [The Game Awards 2023](https://thegameawards.com/rewind/year-2023), [lista de 2023](https://store.epicgames.com/news/the-game-awards-2023-the-winners-the-news-the-games?lang=en-US), [The Game Awards 2024](https://thegameawards.com/rewind/year-2024), [lista de 2024](https://www.famitsu.com/article/202412/27347?page=1).
- **Identificadores de Steam.** Cada Steam App ID aparece en la URL de la ficha del juego. Por ejemplo, Balatro tiene el identificador `2379780`. Se usa el identificador del juego base para relacionar el catalogo con la API. [Ficha de Balatro en Steam](https://store.steampowered.com/app/2379780/).
- **Precios.** CheapShark compara tiendas de PC y publica sus datos en USD. Su API permite consultar `GET /api/1.0/games?steamAppID=2379780`. El campo `cheapest` contiene el precio minimo que CheapShark devuelve entre las tiendas que sigue. [Documentacion de CheapShark](https://apidocs.cheapshark.com/).

## Como ejecutarlo

Necesitas Python 3.12 o posterior. Abre una terminal en la carpeta del proyecto, donde esta `pipeline.py`. En Windows con PowerShell, ejecuta:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe pipeline.py
```

En macOS o Linux, crea el entorno con `python3 -m venv .venv` y usa `.venv/bin/python` como ejecutable en los dos ultimos comandos.

La ejecucion habitual consulta CheapShark en vivo y actualiza `resultados/`. SQLite viene incluido con Python y la base ya esta lista. Para guardar una captura local y generar un informe de prueba, ejecuta:

```powershell
.\.venv\Scripts\python.exe pipeline.py --guardar-captura ..\cheapshark_demo.json --salida resultados-demo
```

Puedes repetir la prueba con los mismos precios sin necesidad de conexion.

```powershell
.\.venv\Scripts\python.exe pipeline.py --sin-internet ..\cheapshark_demo.json --salida resultados-demo
```

## Decisiones de diseno

- **REST, GET y JSON.** El endpoint publico recibe el ID de un juego como parametro de una peticion `GET`. `requests` comprueba el estado HTTP y lee el JSON como una lista de objetos. pandas organiza los campos que usamos en una tabla.
- **Clave de union.** El Steam App ID identifica la ficha del juego aunque cambie su nombre visible. La base impide repetir una nominacion dentro de una edicion. El proceso consulta cada ID una vez y deja un precio por ID antes de combinar las tablas. Esto evita que un registro repetido infle el numero de nominaciones.
- **Datos faltantes y errores.** Los precios negativos, vacios o no numericos quedan sin dato. Si se repite un ID en el JSON, se toma su menor precio valido. La union conserva todos los nominados y las estadisticas usan los precios disponibles. Una respuesta HTTP fallida o una estructura JSON inesperada detiene la ejecucion con un mensaje. Las peticiones tienen tiempo limite y reintentos acotados ante fallos transitorios.
- **Calculo que une las fuentes.** `diferencia_mediana_edicion_usd` resta al precio del juego la mediana de los precios de su edicion. La API aporta el precio y SQLite aporta la edicion que define el grupo. Una diferencia de `-5` significa que el juego cuesta cinco dolares menos que la mediana de su edicion.

## Guion para la demo de 3 a 5 minutos

1. **0:00-0:35.** Presenta la pregunta y da un ejemplo de Steam App ID. Ejecuta `pipeline.py` para consultar precios en vivo.
2. **0:35-1:40.** Muestra el `JOIN` y el `GROUP BY` de SQLite. Senala la peticion `GET` y el campo `cheapest` que se lee de la respuesta.
3. **1:40-2:30.** Explica la union por Steam App ID, la diferencia frente a la mediana y como se evita contar duplicados. Abre el CSV.
4. **2:30-3:40.** Abre el informe. Senala los extremos de precio, la edicion con la menor mediana y donde quedan los ganadores respecto a ella.
5. **3:40-4:10.** Explica que genero Codex y ensena una comprobacion que puedas repetir, como verificar el precio de Balatro en el JSON y su diferencia en el CSV.

## Declaracion de uso de IA

Realice la entrega de forma individual con asistencia de Codex. Use Codex para proponer la pregunta, recopilar las referencias, disenar y generar el catalogo SQL, redactar el pipeline en Python, preparar los graficos y el texto del informe, y escribir este README. Codex ejecuto la consulta en vivo y comprobo que los resultados podian reproducirse con una captura local de las respuestas. Tambien comprobo el cruce por ID, el calculo de medianas y el manejo de precios faltantes y repetidos. La lista de fuentes permite revisar cada dato de forma independiente.
