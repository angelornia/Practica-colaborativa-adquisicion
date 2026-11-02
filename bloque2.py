# PROYECTO COLABORATIVO - BLOQUE 2
# Análisis visual del Mundial 2026 con Plotly y Streamlit

# SECCIÓN 0. IMPORTS, CONFIGURACIÓN Y CARGA DE DATOS 

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Mundial 2026", layout="wide")

# Archivos generados en el Bloque 1 
partidos = pd.read_excel("partidosWC26.xlsx", index_col=0)
eventos = pd.read_excel("eventosWC26.xlsx", index_col=0)
jugadores = pd.read_excel("jugadoresWC2026.xlsx", index_col=0)


# SECCIÓN 1. PREPARACIÓN COMÚN DE DATOS Y DICCIONARIOS 

# Nombres en español para mostrar en los gráficos
nombres_evento = {
    "Goal": "Gol",
    "Assist": "Asistencia",
    "Yellow Card": "Tarjeta amarilla",
    "Red Card": "Tarjeta roja",
    "VAR Review": "Revisión VAR",
    "Penalty Shootout Goal": "Penalti marcado (tanda)",
    "Penalty Shootout Miss": "Penalti fallado (tanda)"
}
orden_eventos = list(nombres_evento.values())

# Un color fijo por tipo de evento, para que coincida en todos los gráficos
colores_evento = {
    "Gol": "#2a9d8f",
    "Asistencia": "#8ab17d",
    "Tarjeta amarilla": "#e9c46a",
    "Tarjeta roja": "#e63946",
    "Revisión VAR": "#6c757d",
    "Penalti marcado (tanda)": "#264653",
    "Penalti fallado (tanda)": "#f4a261"
}

nombres_ronda = {
    "Group Stage": "Fase de grupos",
    "Round of 32": "Dieciseisavos",
    "Round of 16": "Octavos",
    "Quarter-finals": "Cuartos",
    "Semi-finals": "Semifinales",
    "Third-place match": "Tercer puesto",
    "Final": "Final"
}
orden_rondas = list(nombres_ronda.values())

nombres_posicion = {"GK": "Portero", "DEF": "Defensa", "MID": "Centrocampista", "FWD": "Delantero"}
orden_posiciones = list(nombres_posicion.values())

# Columnas en español en los DataFrames
partidos["ronda_es"] = partidos["ronda"].replace(nombres_ronda)
eventos["tipo_es"] = eventos["tipo_evento"].replace(nombres_evento)
jugadores["posicion_es"] = jugadores["posicion"].replace(nombres_posicion)

# Nombre legible de cada partido para los selectores: "1 · Mexico vs South Africa (11/06)"
partidos["partido"] = (
    partidos.index.astype(str) + " · " + partidos["seleccion_local"] + " vs "
    + partidos["seleccion_visitante"] + " (" + partidos["fecha_partido"].dt.strftime("%d/%m") + ")"
)

# Eventos con la información de su partido (ronda, selecciones, prórroga...)
eventos_ext = eventos.reset_index().merge(
    partidos[["partido", "ronda_es", "seleccion_local", "seleccion_visitante", "prorroga"]].reset_index(),
    on="index_partido", how="left"
)

# Lista de selecciones ordenada alfabéticamente
selecciones = sorted(jugadores["seleccion_nacional"].unique())


# SECCIÓN 2. ESTRUCTURA DE LA APLICACIÓN 
# =============================================================================
st.title("Mundial 2026: análisis visual")

tab_analisis1, tab_analisis2, tab_analisis3 = st.tabs([
    "Análisis 1 · Ventanas de partido",
    "Análisis 2 · Rendimiento de jugadores",
    "Análisis 3 · Impacto arbitral"
])

