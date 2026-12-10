
#import os
#headers = {"X-Auth-Token": os.environ["FOOTBALL_DATA_TOKEN"]}
# Aquí iría el token pero por terminos de privacidad se deja índicado como sería


import requests
import pandas as pd
import os
import time
import plotly.express as px
import streamlit as st

descargar_mundial = False

if descargar_mundial:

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

        if jugadores_api.shape[0] > 0:
            jugadores_api.to_excel(
                "jugadores_mundial_api.xlsx",
                index=False
            )

else:

    jugadores_api = pd.read_excel("jugadores_mundial_api.xlsx")

print(jugadores_api.head())
print(jugadores_api.shape)

# APARTADO 3. DISTRIBUCION DE FECHAS DE NACIMIENTO

jugadores = pd.read_excel("jugadoresWC2026.xlsx")

print(jugadores.head())
print(jugadores.shape)

# APARTADO 3. DISTRIBUCION DE FECHAS DE NACIMIENTO

# 3.1. Limpieza y preparación de los datos

# Eliminamos los entrenadores que aparecen en la API.
jugadores = jugadores_api[jugadores_api["position"] != "Coach"].copy()

# Convertimos las fechas de nacimiento a formato datetime.
jugadores["fecha_nacimiento"] = pd.to_datetime(
    jugadores["fecha_nacimiento"]
)

print("Jugadores totales:", jugadores.shape[0])

print("Fechas de nacimiento desconocidas:",
      jugadores["fecha_nacimiento"].isna().sum())

# Eliminamos los jugadores sin fecha de nacimiento
# únicamente para este análisis.
jugadores_nacimiento = jugadores.dropna(
    subset=["fecha_nacimiento"]
).copy()

# Extraemos el mes de nacimiento de cada jugador.
jugadores_nacimiento["mes"] = jugadores_nacimiento["fecha_nacimiento"].dt.strftime("%m").astype(int)


# 3.2. Distribución de nacimientos por meses

nacimientos = jugadores_nacimiento["mes"].value_counts()
nacimientos = nacimientos.sort_index()
nacimientos = nacimientos.reset_index()

nacimientos.columns = ["mes", "numero_jugadores"]

nombres_meses = {
    1: "Enero",
    2: "Febrero",
    3: "Marzo",
    4: "Abril",
    5: "Mayo",
    6: "Junio",
    7: "Julio",
    8: "Agosto",
    9: "Septiembre",
    10: "Octubre",
    11: "Noviembre",
    12: "Diciembre"
}

nacimientos["mes"] = nacimientos["mes"].replace(nombres_meses)


# 3.3. Distribución de nacimientos por trimestres

# Agrupamos los meses en cuatro trimestres.
jugadores_nacimiento["trimestre"] = (
    (jugadores_nacimiento["mes"] - 1) // 3
) + 1

nacimientos_trimestre = jugadores_nacimiento["trimestre"].value_counts()
nacimientos_trimestre = nacimientos_trimestre.sort_index()
nacimientos_trimestre = nacimientos_trimestre.reset_index()

nacimientos_trimestre.columns = ["trimestre", "numero_jugadores"]

nombres_trimestres = {
    1: "Enero - Marzo",
    2: "Abril - Junio",
    3: "Julio - Septiembre",
    4: "Octubre - Diciembre"
}

nacimientos_trimestre["trimestre"] = nacimientos_trimestre["trimestre"].replace(nombres_trimestres)

# Calculamos el porcentaje de jugadores de cada trimestre.
nacimientos_trimestre["porcentaje"] = (
    nacimientos_trimestre["numero_jugadores"] /
    jugadores_nacimiento.shape[0] * 100
).round(2)


# 3.4. Visualización de los resultados

st.header("3. Distribución de las fechas de nacimiento")

st.caption(
    "Jugadores con fecha de nacimiento disponible: " +
    str(jugadores_nacimiento.shape[0]) + " de " +
    str(jugadores.shape[0])
)

# Gráfico de nacimientos por meses.

fig_nacimientos = px.bar(
    nacimientos,
    x="mes",
    y="numero_jugadores",
    text_auto=True,
    labels={
        "mes": "Mes de nacimiento",
        "numero_jugadores": "Número de jugadores"
    },
    title="Distribución de nacimientos por meses"
)

fig_nacimientos.update_layout(template="plotly_white")

st.plotly_chart(fig_nacimientos)


# Gráfico de nacimientos por trimestres.

fig_trimestres = px.bar(
    nacimientos_trimestre,
    x="trimestre",
    y="porcentaje",
    text_auto=".2f",
    hover_data=["numero_jugadores"],
    labels={
        "trimestre": "Trimestre de nacimiento",
        "porcentaje": "Porcentaje de jugadores (%)",
        "numero_jugadores": "Número de jugadores"
    },
    title="Distribución de nacimientos por trimestres"
)

fig_trimestres.update_layout(template="plotly_white")

st.plotly_chart(fig_trimestres)


# 3.5. Análisis y conclusiones

primer_semestre = jugadores_nacimiento[
    jugadores_nacimiento["mes"] <= 6
].shape[0]

segundo_semestre = jugadores_nacimiento[
    jugadores_nacimiento["mes"] > 6
].shape[0]

porcentaje_primer = round(
    primer_semestre / jugadores_nacimiento.shape[0] * 100, 2
)

porcentaje_segundo = round(
    segundo_semestre / jugadores_nacimiento.shape[0] * 100, 2
)

st.subheader("Conclusiones")

st.write(
    "El " + str(porcentaje_primer) +
    "% de los jugadores nació durante el primer semestre del año, "
    "frente al " + str(porcentaje_segundo) +
    "% que nació durante el segundo semestre."
)

if primer_semestre > segundo_semestre:

    st.write(
    "Se observa una mayor presencia de jugadores nacidos durante "
    "la primera mitad del año. Como se observa en la gráfica, "
    "la cantidad de jugadores por trimestre también presenta una "
    "tendencia descendente. Estos resultados son compatibles con "
    "el efecto de la edad relativa, según el cual los jugadores "
    "nacidos en los primeros meses del año pueden presentar ciertas "
    "ventajas durante sus etapas de formación deportiva."
    )   

st.write(
    "Sin embargo, esta distribución no permite demostrar por sí sola "
    "que exista una relación causal entre la fecha de nacimiento "
    "y el éxito deportivo."
)


# APARTADO 4. ANALISIS DE LAS CINCO GRANDES LIGAS

# 4.1. Adquisición de datos mediante la API

ligas = {
    "PD": "LaLiga",
    "PL": "Premier League",
    "BL1": "Bundesliga",
    "SA": "Serie A",
    "FL1": "Ligue 1"
}

descargar_ligas = False

if descargar_ligas:

    URL = "https://api.football-data.org/v4"

    headers = {
        "Accept": "application/json",
        "X-Auth-Token": os.environ["FOOTBALL_DATA_TOKEN"]
    }

    params = {"season": 2025}

    for codigo in ligas:

        print("\nDescargando:", ligas[codigo])

        r = requests.get(
            URL + "/competitions/" + codigo + "/teams",
            params=params,
            headers=headers,
            timeout=10
        )

        print("Código de estado:", r.status_code)

        r.raise_for_status()

        if "application/json" in r.headers["Content-Type"]:

            datos = r.json()

            print("Número de equipos:", len(datos["teams"]))

            if "season" in datos:
                print("Temporada:", datos["season"])

            # Guardamos los clubes de cada liga.
            clubes_liga = pd.json_normalize(datos["teams"])

            clubes_liga = clubes_liga[["id", "name"]].copy()

            clubes_liga.columns = ["id_club", "club_jugador"]

            clubes_liga["liga"] = ligas[codigo]

            clubes_liga.to_excel(
                "clubes_" + codigo + ".xlsx",
                index=False
            )

            # Comprobamos qué equipos contienen plantillas.
            equipos_con_plantilla = []

            for equipo in datos["teams"]:

                if "squad" in equipo and equipo["squad"]:

                    equipos_con_plantilla.append(equipo)

            print("Equipos con plantilla:",
                  len(equipos_con_plantilla))

            # Si la API no devuelve jugadores, detenemos
            # las consultas para no desperdiciar peticiones.
            if len(equipos_con_plantilla) == 0:

                print("No se han obtenido plantillas")
                break

            # Transformamos el JSON en un DataFrame.
            jugadores_liga = pd.json_normalize(
                equipos_con_plantilla,
                record_path="squad",
                meta=["id", "name"],
                meta_prefix="club_"
            )

            jugadores_liga = jugadores_liga.rename(columns={
                "id": "id_jugador",
                "name": "nombre_jugador",
                "dateOfBirth": "fecha_nacimiento",
                "club_id": "id_club",
                "club_name": "club_jugador"
            })

            jugadores_liga["liga"] = ligas[codigo]

            print(jugadores_liga.head())
            print("Dimensiones:", jugadores_liga.shape)

            # Guardamos los resultados para evitar
            # realizar nuevamente las mismas peticiones.
            jugadores_liga.to_excel(
                "jugadores_" + codigo + ".xlsx",
                index=False
            )

            time.sleep(0.5)


# 4.2. TRATAMIENTO Y COMBINACION DE LOS DATOS

# Unimos los DataFrames de jugadores de las cinco grandes ligas.

jugadores_ligas = pd.concat([
    pd.read_excel("jugadores_PD.xlsx"),
    pd.read_excel("jugadores_PL.xlsx"),
    pd.read_excel("jugadores_BL1.xlsx"),
    pd.read_excel("jugadores_SA.xlsx"),
    pd.read_excel("jugadores_FL1.xlsx")
], ignore_index=True)

# Comprobamos las dimensiones y los identificadores duplicados.

print("Dimensiones:", jugadores_ligas.shape)

print("Identificadores duplicados:",
      jugadores_ligas["id_jugador"].duplicated().sum())

# Cruzamos los jugadores del Mundial con los jugadores
# de las cinco grandes ligas mediante su identificador.

jugadores_mundial_ligas = jugadores.merge(
    jugadores_ligas[["id_jugador", "club_jugador", "liga"]],
    on="id_jugador",
    how="left"
)

# Clasificamos a los jugadores que no aparecen en las
# plantillas descargadas dentro de la categoría Otras ligas.

jugadores_mundial_ligas["liga"] = jugadores_mundial_ligas["liga"].fillna("Otras ligas")

# Comprobamos la distribución de los jugadores.

print("Distribución de jugadores por liga:")
print(jugadores_mundial_ligas["liga"].value_counts())

# Comprobamos que no hemos perdido ni duplicado jugadores.

print("Jugadores antes del merge:", jugadores.shape[0])
print("Jugadores después del merge:", jugadores_mundial_ligas.shape[0])

# Calculamos el número de jugadores de las cinco grandes ligas.

jugadores_grandes_ligas = jugadores_mundial_ligas[
    jugadores_mundial_ligas["liga"] != "Otras ligas"
]

total_grandes_ligas = jugadores_grandes_ligas.shape[0]

total_mundial = jugadores_mundial_ligas.shape[0]

porcentaje_grandes_ligas = round(
    total_grandes_ligas / total_mundial * 100, 2
)

print("Jugadores de las cinco grandes ligas:", total_grandes_ligas)

print("Porcentaje de jugadores de las cinco grandes ligas:",
      porcentaje_grandes_ligas, "%")




# 4.3. VISUALIZACION DE LOS RESULTADOS

st.header("4. Representación de las cinco grandes ligas")

# Establecemos un color para cada liga.

colores_ligas = {
    "Premier League": "#77398C",
    "Bundesliga": "#D62828",
    "LaLiga": "#F4A261",
    "Ligue 1": "#457B9D",
    "Serie A": "#2A9D8F",
    "Otras ligas": "#B0B0B0"
}

# GRAFICO 1. Numero de jugadores por liga

distribucion_ligas = jugadores_grandes_ligas["liga"].value_counts()
distribucion_ligas = distribucion_ligas.reset_index()
distribucion_ligas.columns = ["liga", "numero_jugadores"]

fig_ligas = px.bar(
    distribucion_ligas,
    x="liga",
    y="numero_jugadores",
    color="liga",
    color_discrete_map=colores_ligas,
    text_auto=True,
    labels={
        "liga": "Liga",
        "numero_jugadores": "Número de jugadores"
    },
    title="Representación de las cinco grandes ligas en el Mundial"
)

fig_ligas.update_layout(
    template="plotly_white",
    showlegend=False
)

fig_ligas.update_traces(offsetgroup="0")

st.plotly_chart(fig_ligas)


# GRAFICO 2. Grandes ligas frente al resto

distribucion_general = pd.DataFrame({
    "categoria": ["Cinco grandes ligas", "Otras ligas"],
    "numero_jugadores": [
        total_grandes_ligas,
        total_mundial - total_grandes_ligas
    ]
})

fig_general = px.pie(
    distribucion_general,
    names="categoria",
    values="numero_jugadores",
    color="categoria",
    color_discrete_map={
        "Cinco grandes ligas": "#457B9D",
        "Otras ligas": "#B0B0B0"
    },
    hole=0.4,
    title="Grandes ligas frente al resto de ligas"
)

fig_general.update_traces(textinfo="percent+value")

fig_general.update_layout(template="plotly_white")

st.plotly_chart(fig_general)


# GRAFICO 3. Distribucion de jugadores por seleccion

distribucion_selecciones = jugadores_mundial_ligas.groupby(
    ["seleccion_nacional", "liga"]
)["id_jugador"].count().reset_index()

distribucion_selecciones.columns = [
    "seleccion_nacional",
    "liga",
    "numero_jugadores"
]

# Creamos un selector para escoger una selección
# o visualizar todas simultáneamente.

selecciones = ["Todas"] + sorted(
    jugadores_mundial_ligas["seleccion_nacional"].unique()
)

seleccion_elegida = st.selectbox(
    "Escoge una selección nacional",
    selecciones
)

if seleccion_elegida == "Todas":

    datos_grafico = distribucion_selecciones

    altura = 1100

else:

    datos_grafico = distribucion_selecciones[
        distribucion_selecciones["seleccion_nacional"] == seleccion_elegida
    ]

    altura = 350

fig_selecciones = px.bar(
    datos_grafico,
    x="numero_jugadores",
    y="seleccion_nacional",
    color="liga",
    color_discrete_map=colores_ligas,
    orientation="h",
    barmode="stack",
    labels={
        "numero_jugadores": "Número de jugadores",
        "seleccion_nacional": "Selección",
        "liga": "Liga"
    },
    title="Distribución de jugadores por selección nacional"
)

fig_selecciones.update_layout(
    template="plotly_white",
    height=altura,
    barmode="stack"
)

fig_selecciones.update_traces(offsetgroup="0")

st.plotly_chart(fig_selecciones)


# GRAFICO 4. Comparacion historica entre Mundiales

# Utilizamos los datos históricos proporcionados
# por el enunciado de la práctica.

mundiales = pd.DataFrame({
    "mundial": ["2018", "2022", "2026"],
    "jugadores_totales": [736, 831, total_mundial],
    "grandes_ligas": [385, 417, total_grandes_ligas]
})

mundiales["porcentaje"] = (
    mundiales["grandes_ligas"] /
    mundiales["jugadores_totales"] * 100
).round(2)

fig_historico = px.bar(
    mundiales,
    x="mundial",
    y="porcentaje",
    text_auto=".2f",
    hover_data=["jugadores_totales", "grandes_ligas"],
    labels={
        "mundial": "Edición del Mundial",
        "porcentaje": "Jugadores de las grandes ligas (%)",
        "jugadores_totales": "Jugadores totales",
        "grandes_ligas": "Jugadores de las grandes ligas"
    },
    title="Evolución de la representación de las grandes ligas"
)

fig_historico.update_layout(template="plotly_white")

st.plotly_chart(fig_historico)


# 4.4. CONCLUSIONES

st.subheader("Conclusiones")

st.write(
    "La Premier League es la liga con mayor representación "
    "en el Mundial 2026, seguida de la Bundesliga, LaLiga, "
    "Ligue 1 y Serie A."
)

st.write(
    "Aunque el número absoluto de jugadores de las cinco "
    "grandes ligas ha aumentado respecto a los Mundiales "
    "anteriores, su representación porcentual ha disminuido."
)

st.write(
    "Esta disminución es compatible con una mayor diversidad "
    "de ligas de procedencia tras la ampliación del Mundial "
    "a 48 selecciones, aunque no permite demostrar que la "
    "ampliación sea la única causa."
)


