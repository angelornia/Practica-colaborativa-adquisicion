import os

headers = {"X-Auth-Token": os.environ["FOOTBALL_DATA_TOKEN"]}
# PROYECTO COLABORATIVO - BLOQUE 4
# ALUMNO A - Apartados 2, 3 y 4

import requests
import pandas as pd
import os
import time

# APARTADO 2. CONSULTA A LA API DE FOOTBALL-DATA

URL = "https://api.football-data.org/v4"

headers = {
    "Accept": "application/json",
    "X-Auth-Token": os.environ["FOOTBALL_DATA_TOKEN"]
}

params = {"season": 2026}

r = requests.get(
    URL + "/competitions/WC/teams",
    params=params,
    headers=headers,
    timeout=10
)

print("Código de estado:", r.status_code)

r.raise_for_status()

if "application/json" in r.headers["Content-Type"]:

    datos = r.json()

    print("Número de selecciones:", len(datos["teams"]))

    jugadores_api = pd.json_normalize(
        datos["teams"],
        record_path="squad",
        meta=["name"],
        meta_prefix="seleccion_"
    )

    jugadores_api = jugadores_api.rename(columns={
        "id": "id_jugador",
        "name": "nombre_jugador",
        "dateOfBirth": "fecha_nacimiento",
        "seleccion_name": "seleccion_nacional"
    })

    print(jugadores_api.head())
    print(jugadores_api.shape)

    if jugadores_api.shape[0] > 0:
        jugadores_api.to_excel(
        "jugadores_mundial_api.xlsx",
        index=False
    )