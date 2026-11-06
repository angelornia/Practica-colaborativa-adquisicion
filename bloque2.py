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

st.title("Mundial 2026: análisis visual")

tab_analisis1, tab_analisis2, tab_analisis3 = st.tabs([
    "Análisis 1 · Ventanas de partido",
    "Análisis 2 · Rendimiento de jugadores",
    "Análisis 3 · Impacto arbitral"
])


# ANÁLISIS 1. VENTANAS DE PARTIDO 

with tab_analisis1:
    st.header("Análisis 1. Ventanas de partido")

    # EJERCICIO 1. Eventos de un partido (gráfico de barras)
    
    st.subheader("1. Eventos de un partido")

    partido_ej1 = st.selectbox("Partido", partidos["partido"], key="ej1_partido")

    ev_ej1 = eventos_ext[eventos_ext["partido"] == partido_ej1].copy()
    # Cada evento cuenta como 1: si hay varios en el mismo minuto, las barras se apilan
    ev_ej1["n_eventos"] = 1

    if ev_ej1.empty:
        st.info("No hay eventos registrados en este partido.")
    else:
        fig_ej1 = px.bar(
            ev_ej1, x="minuto_evento", y="n_eventos", color="tipo_es",
            color_discrete_map=colores_evento,
            category_orders={"tipo_es": orden_eventos},
            hover_name="nombre_jugador",
            hover_data={"seleccion_evento": True, "minuto_evento": True, "tipo_es": True, "n_eventos": False},
            labels={"minuto_evento": "Minuto", "n_eventos": "Eventos", "tipo_es": "Tipo de evento",
                    "seleccion_evento": "Selección"}
        )
        fig_ej1.update_layout(template="plotly_white", title=partido_ej1, legend_title_text="Tipo de evento")
        # El eje llega al 125 para que se vea la tanda de penaltis (minuto 121)
        fig_ej1.update_xaxes(title="Minuto de partido", range=[0, 125], dtick=15)
        fig_ej1.update_yaxes(title="Número de eventos", dtick=1)
        st.plotly_chart(fig_ej1, width="stretch", key="ej1_grafico")
        st.caption("Al pasar el ratón por cada barra se ve el jugador, su selección y el minuto. "
                   "El minuto 121 corresponde a la tanda de penaltis.")

        st.dataframe(
            ev_ej1[["minuto_evento", "tipo_es", "nombre_jugador", "seleccion_evento"]].rename(columns={
                "minuto_evento": "Minuto", "tipo_es": "Evento", "nombre_jugador": "Jugador",
                "seleccion_evento": "Selección"}),
            hide_index=True
        )

    
    # EJERCICIO 2. Densidad de eventos a lo largo del partido (mapa de calor)
    
    st.subheader("2. ¿En qué minutos se concentran los eventos?")

    # Los eventos de la tanda de penaltis no ocurren durante el tiempo de juego: se excluyen
    ev_ej2 = eventos_ext[~eventos_ext["tipo_evento"].str.contains("Penalty Shootout")].copy()

    # En partidos sin prórroga, los minutos > 90 son descuento de la 2ª parte: los contamos en el 76-90
    ev_ej2["minuto_tramo"] = ev_ej2["minuto_evento"]
    ev_ej2.loc[(ev_ej2["prorroga"] == "NO") & (ev_ej2["minuto_evento"] > 90), "minuto_tramo"] = 90

    # Tramos de 15 minutos: 1-15, 16-30, ..., 76-90 y los dos de la prórroga (91-105 y 106-120)
    inicio_tramo = ((ev_ej2["minuto_tramo"] - 1) // 15) * 15
    ev_ej2["tramo"] = (inicio_tramo + 1).astype(str) + "-" + (inicio_tramo + 15).astype(str) + "'"
    orden_tramos = ["1-15'", "16-30'", "31-45'", "46-60'", "61-75'", "76-90'", "91-105'", "106-120'"]

    tipos_ej2 = [t for t in orden_eventos if "tanda" not in t]
    col1_ej2, col2_ej2 = st.columns(2)
    filtro_tipo_ej2 = col1_ej2.multiselect("Tipo de evento", tipos_ej2, default=["Gol"], key="ej2_tipo")
    filtro_ronda_ej2 = col2_ej2.multiselect("Ronda", orden_rondas, default=orden_rondas, key="ej2_ronda")

    ev_ej2 = ev_ej2[ev_ej2["tipo_es"].isin(filtro_tipo_ej2) & ev_ej2["ronda_es"].isin(filtro_ronda_ej2)]

    if ev_ej2.empty:
        st.info("No hay eventos con estos filtros.")
    else:
        # Tabla tipo de evento x tramo con el número de eventos (0 donde no hay ninguno)
        tabla_ej2 = ev_ej2.pivot_table(index="tipo_es", columns="tramo", values="index_evento",
                                       aggfunc="count", fill_value=0)
        tabla_ej2 = tabla_ej2.reindex(columns=orden_tramos, fill_value=0)

        fig_ej2 = px.imshow(
            tabla_ej2, text_auto=True, aspect="auto", color_continuous_scale="Reds",
            labels={"x": "Tramo del partido", "y": "Tipo de evento", "color": "Eventos"}
        )
        fig_ej2.update_layout(template="plotly_white", title="Número de eventos por tramo de 15 minutos")
        st.plotly_chart(fig_ej2, width="stretch", key="ej2_mapa")
        st.caption("Los tramos 91-105' y 106-120' son la prórroga, que solo se juega en algunos partidos de "
                   "eliminatoria. En partidos sin prórroga, el descuento de la 2ª parte se cuenta en 76-90'.")

        # Para comparar partes de distinta duración y jugadas en distinto número de partidos,
        # calculamos la media de eventos por partido y por cada 15 minutos jugados
        partidos_ej2 = partidos[partidos["ronda_es"].isin(filtro_ronda_ej2)]
        n_partidos = partidos_ej2.shape[0]
        n_prorrogas = (partidos_ej2["prorroga"] == "SI").sum()

        ev_ej2["parte"] = "2ª parte (46-90')"
        ev_ej2.loc[ev_ej2["minuto_tramo"] <= 45, "parte"] = "1ª parte (1-45')"
        ev_ej2.loc[ev_ej2["minuto_tramo"] > 90, "parte"] = "Prórroga (91-120')"

        resumen_ej2 = pd.DataFrame({
            "parte": ["1ª parte (1-45')", "2ª parte (46-90')", "Prórroga (91-120')"],
            "partidos": [n_partidos, n_partidos, n_prorrogas],
            "minutos": [45, 45, 30]
        })
        conteo_ej2 = ev_ej2["parte"].value_counts()
        resumen_ej2["eventos"] = resumen_ej2["parte"].map(conteo_ej2).fillna(0).astype(int)
        resumen_ej2["eventos_partido_15min"] = (
            resumen_ej2["eventos"] / resumen_ej2["partidos"] / (resumen_ej2["minutos"] / 15)
        ).round(2)
        # Si en las rondas filtradas no hubo prórrogas, esa fila no se puede calcular
        resumen_ej2 = resumen_ej2[resumen_ej2["partidos"] > 0]

        fig_ej2b = px.bar(
            resumen_ej2, x="parte", y="eventos_partido_15min", text_auto=".2f",
            hover_data=["eventos", "partidos"],
            labels={"parte": "", "eventos_partido_15min": "Eventos por partido cada 15 min",
                    "eventos": "Eventos", "partidos": "Partidos"}
        )
        fig_ej2b.update_layout(template="plotly_white", title="Comparación entre partes (media por partido)")
        st.plotly_chart(fig_ej2b, width="stretch", key="ej2_partes")


    # EJERCICIO 3. Eventos a favor y en contra de una selección (gráfico circular)

    st.subheader("3. Eventos a favor y en contra de una selección")

    seleccion_ej3 = st.selectbox("Selección", selecciones, key="ej3_seleccion")

    # Todos los eventos de los partidos que jugó la selección (los suyos y los de sus rivales)
    ev_ej3 = eventos_ext[
        (eventos_ext["seleccion_local"] == seleccion_ej3) | (eventos_ext["seleccion_visitante"] == seleccion_ej3)
    ].copy()

    # Un evento es A FAVOR si beneficia a la selección:
    #   - eventos positivos de la propia selección (gol, asistencia, penalti marcado en la tanda)
    #   - eventos negativos del rival (tarjetas, revisiones VAR, penalti fallado en la tanda)
    # y EN CONTRA en los casos contrarios (una amarilla propia o un gol del rival).
    eventos_positivos = ["Gol", "Asistencia", "Penalti marcado (tanda)"]
    es_propio = ev_ej3["seleccion_evento"] == seleccion_ej3
    es_positivo = ev_ej3["tipo_es"].isin(eventos_positivos)

    ev_ej3["sentido"] = "En contra"
    ev_ej3.loc[(es_propio & es_positivo) | (~es_propio & ~es_positivo), "sentido"] = "A favor"
    ev_ej3["categoria"] = ev_ej3["tipo_es"] + " " + ev_ej3["sentido"].str.lower()

    if ev_ej3.empty:
        st.info("No hay eventos registrados para esta selección.")
    else:
        resumen_ej3 = ev_ej3.groupby(["sentido", "categoria"], as_index=False).agg(
            eventos=("index_evento", "count")
        )
        # Primero todas las porciones a favor y después las de en contra
        resumen_ej3 = resumen_ej3.sort_values(["sentido", "eventos"], ascending=[True, False])

        fig_ej3 = px.pie(
            resumen_ej3, names="categoria", values="eventos", color="sentido",
            color_discrete_map={"A favor": "#2a9d8f", "En contra": "#e63946"}, hole=0.4
        )
        # sort=False respeta el orden de la tabla; el borde blanco separa porciones del mismo color
        fig_ej3.update_traces(sort=False, textinfo="label+value", marker_line_color="white",
                              marker_line_width=2)
        fig_ej3.update_layout(template="plotly_white", showlegend=False,
                              title="Eventos de " + seleccion_ej3 + " en el Mundial (verde: a favor, rojo: en contra)")
        st.plotly_chart(fig_ej3, width="stretch", key="ej3_circular")

        n_partidos_ej3 = ev_ej3["index_partido"].nunique()
        st.caption(seleccion_ej3 + " tiene eventos registrados en " + str(n_partidos_ej3) + " partidos. "
                   "Las tarjetas y revisiones VAR del rival se cuentan a favor; las propias, en contra.")
        st.dataframe(resumen_ej3.rename(columns={"sentido": "Sentido", "categoria": "Evento",
                                                 "eventos": "Número"}), hide_index=True)


# ANÁLISIS 2. RENDIMIENTO DE JUGADORES CLAVE

with tab_analisis2:
    st.header("Análisis 2. Rendimiento de jugadores clave")

    
    # EJERCICIO 4. Valor de mercado vs calificación media (gráfico de dispersión) 
   
    st.subheader("4. Valor de mercado frente a calificación media")

    # Solo jugadores con al menos 180 minutos jugados (y con calificación)
    base_ej4 = jugadores[(jugadores["minutos_jugados"] >= 180) & jugadores["calificacion_media"].notna()]
    base_ej4 = base_ej4.reset_index()

    col1_ej4, col2_ej4, col3_ej4 = st.columns(3)
    filtro_sel_ej4 = col1_ej4.multiselect("Selección (vacío = todas)", selecciones, key="ej4_seleccion")
    filtro_pj_ej4 = col2_ej4.slider(
        "Partidos jugados", int(base_ej4["partidos_jugados"].min()), int(base_ej4["partidos_jugados"].max()),
        (int(base_ej4["partidos_jugados"].min()), int(base_ej4["partidos_jugados"].max())), key="ej4_partidos"
    )
    filtro_pos_ej4 = col3_ej4.multiselect("Posición", orden_posiciones, default=orden_posiciones, key="ej4_posicion")

    vista_ej4 = base_ej4[
        base_ej4["partidos_jugados"].between(*filtro_pj_ej4) & base_ej4["posicion_es"].isin(filtro_pos_ej4)
    ]
    if filtro_sel_ej4:
        vista_ej4 = vista_ej4[vista_ej4["seleccion_nacional"].isin(filtro_sel_ej4)]

    if vista_ej4.empty:
        st.info("No hay jugadores con estos filtros.")
    else:
        fig_ej4 = px.scatter(
            vista_ej4, x="valor_mercado", y="calificacion_media", color="posicion_es",
            category_orders={"posicion_es": orden_posiciones},
            hover_name="nombre_jugador",
            hover_data={"seleccion_nacional": True, "club_jugador": True, "partidos_jugados": True,
                        "minutos_jugados": True, "goles": True, "valor_mercado": ":.1f"},
            labels={"valor_mercado": "Valor de mercado (M€)", "calificacion_media": "Calificación media",
                    "posicion_es": "Posición", "seleccion_nacional": "Selección", "club_jugador": "Club",
                    "partidos_jugados": "Partidos", "minutos_jugados": "Minutos", "goles": "Goles"},
            log_x=True, opacity=0.75
        )
        fig_ej4.update_layout(template="plotly_white", legend_title_text="Posición",
                              title="Valor de mercado vs calificación media (≥ 180 minutos jugados)")
        st.plotly_chart(fig_ej4, width="stretch", key="ej4_dispersion")

        # Correlación entre ambas variables para la selección actual.
        # Pearson mide relación lineal; Spearman usa el orden de los valores y es más adecuado
        # porque el valor de mercado está muy concentrado en pocos jugadores muy caros.
        if vista_ej4.shape[0] >= 3:
            pearson_ej4 = vista_ej4["valor_mercado"].corr(vista_ej4["calificacion_media"], method="pearson")
            spearman_ej4 = vista_ej4["valor_mercado"].corr(vista_ej4["calificacion_media"], method="spearman")
            st.caption(str(vista_ej4.shape[0]) + " jugadores · correlación de Pearson: "
                       + str(round(pearson_ej4, 2)) + " · correlación de Spearman: " + str(round(spearman_ej4, 2))
                       + " · eje horizontal en escala logarítmica")

                       
    # EJERCICIO 5. Métricas por minuto y top 15 de jugadores
    st.subheader("5. Top 15 por métrica de rendimiento")

    # Ranking de valor de mercado entre TODOS los jugadores del Mundial.Se calcula antes de filtrar para que la posición no cambie al aplicar los filtros.
    base_ej5 = jugadores.reset_index()
    base_ej5["ranking_valor"] = base_ej5["valor_mercado"].rank(ascending=False, method="min").astype(int)
    base_ej5 = base_ej5[base_ej5["minutos_jugados"] > 0].copy()
    base_ej5["ranking_valor_txt"] = base_ej5["ranking_valor"].astype(str) + "º"

    base_ej5["goles_minuto"] = base_ej5["goles"] / base_ej5["minutos_jugados"]
    base_ej5["goles_asistencias_minuto"] = (base_ej5["goles"] + base_ej5["asistencias"]) / base_ej5["minutos_jugados"]
    base_ej5["asistencias_minuto"] = base_ej5["asistencias"] / base_ej5["minutos_jugados"]
    base_ej5["goles_concedidos_minuto"] = base_ej5["goles_concedidos"] / base_ej5["minutos_jugados"]
    base_ej5["amarillas_minuto"] = base_ej5["tarjetas_amarillas"] / base_ej5["minutos_jugados"]
    base_ej5["rojas_minuto"] = base_ej5["tarjetas_rojas"] / base_ej5["minutos_jugados"]

    # Aquí ajustamos las ponderaciones estipuladas por el enunciado
    # Los jugadores de campo no tienen goles concedidos (no aplica), así que cuentan como 0.
    base_ej5["indice_agregado_minuto"] = (
        1.0 * base_ej5["goles_minuto"]
        + 0.5 * base_ej5["goles_asistencias_minuto"]
        + 0.5 * base_ej5["asistencias_minuto"]
        - 0.5 * base_ej5["goles_concedidos_minuto"].fillna(0)
        - 0.2 * base_ej5["amarillas_minuto"]
        - 1.0 * base_ej5["rojas_minuto"]
    )

    # Nombre visible de cada métrica -> (columna, True si "mejor" es un valor más alto)
    metricas_ej5 = {
        "Goles por minuto": ("goles_minuto", True),
        "Goles + asistencias por minuto": ("goles_asistencias_minuto", True),
        "Asistencias por minuto": ("asistencias_minuto", True),
        "Goles concedidos por minuto (porteros)": ("goles_concedidos_minuto", False),
        "Tarjetas amarillas por minuto": ("amarillas_minuto", False),
        "Tarjetas rojas por minuto": ("rojas_minuto", False),
        "Índice agregado de rendimiento": ("indice_agregado_minuto", True)
    }

    col1_ej5, col2_ej5 = st.columns(2)
    metrica_ej5 = col1_ej5.selectbox("Métrica", list(metricas_ej5.keys()), index=6, key="ej5_metrica")
    # Hemos incluido un minimo de minutos ya que con pocos minutos las métricas por minuto se disparan.
    min_minutos_ej5 = col2_ej5.slider("Minutos jugados mínimos", 0, 600, 180, step=30, key="ej5_minutos")

    columna_ej5, mas_es_mejor = metricas_ej5[metrica_ej5]
    vista_ej5 = base_ej5[(base_ej5["minutos_jugados"] >= min_minutos_ej5) & base_ej5[columna_ej5].notna()]


    # En caso de empate, va primero quien ha jugado más minutos.
    top_ej5 = vista_ej5.sort_values([columna_ej5, "minutos_jugados"], ascending=[not mas_es_mejor, False]).head(15)

    if top_ej5.empty:
        st.info("No hay jugadores con estos filtros.")
    else:
        # Se muestra el valor por cada 90 minutos (valor por minuto x 90) para que se lea mejor;
        # el orden del ranking es exactamente el mismo
        top_ej5 = top_ej5.copy()
        top_ej5["valor_90"] = (top_ej5[columna_ej5] * 90).round(2)
        top_ej5["etiqueta"] = top_ej5["valor_90"].astype(str) + "  ·  valor: " + top_ej5["ranking_valor_txt"]

        fig_ej5 = px.bar(
            top_ej5, x="valor_90", y="nombre_jugador", orientation="h", color="posicion_es",
            category_orders={"posicion_es": orden_posiciones}, text="etiqueta",
            hover_data={"seleccion_nacional": True, "minutos_jugados": True, "valor_mercado": ":.1f",
                        "ranking_valor_txt": True, "etiqueta": False},
            labels={"valor_90": metrica_ej5.replace("por minuto", "") + " (por cada 90 min)",
                    "nombre_jugador": "", "posicion_es": "Posición", "seleccion_nacional": "Selección",
                    "minutos_jugados": "Minutos", "valor_mercado": "Valor (M€)",
                    "ranking_valor_txt": "Ranking de valor"}
        )
        # El mejor arriba
        fig_ej5.update_yaxes(categoryorder="array", categoryarray=list(top_ej5["nombre_jugador"])[::-1])
        fig_ej5.update_traces(textposition="outside")
        fig_ej5.update_layout(template="plotly_white", height=600, legend_title_text="Posición",
                                title="Top 15: " + metrica_ej5 + " (mín. " + str(min_minutos_ej5) + " minutos)")
        st.plotly_chart(fig_ej5, width="stretch", key="ej5_top15")

        n_top100 = (top_ej5["ranking_valor"] <= 100).sum()
        st.caption("Junto a cada barra aparece su posición en el ranking de valor de mercado de los "
                    + str(jugadores.shape[0]) + " jugadores del Mundial. " + str(n_top100)
                    + " de estos 15 jugadores están entre los 100 más valiosos.")



    # EJERCICIO 6. Minutos, calificación y valor de mercado (gráfico de burbujas)
    st.subheader("6. Minutos jugados, calificación y valor de mercado")

    base_ej6 = jugadores[(jugadores["minutos_jugados"] > 0) & jugadores["calificacion_media"].notna()].reset_index()
    base_ej6["marcador"] = "No ha marcado"
    base_ej6.loc[base_ej6["goles"] > 0, "marcador"] = "Ha marcado"

    col1_ej6, col2_ej6 = st.columns(2)
    filtro_sel_ej6 = col1_ej6.multiselect("Selección (vacío = todas)", selecciones, key="ej6_seleccion")
    filtro_pos_ej6 = col2_ej6.multiselect("Posición", orden_posiciones, default=orden_posiciones, key="ej6_posicion")

    vista_ej6 = base_ej6[base_ej6["posicion_es"].isin(filtro_pos_ej6)]
    if filtro_sel_ej6:
        vista_ej6 = vista_ej6[vista_ej6["seleccion_nacional"].isin(filtro_sel_ej6)]

    if vista_ej6.empty:
        st.info("No hay jugadores con estos filtros.")
    else:
        fig_ej6 = px.scatter(
            vista_ej6, x="minutos_jugados", y="calificacion_media", size="valor_mercado", color="marcador",
            color_discrete_map={"Ha marcado": "#e63946", "No ha marcado": "#a8b2bd"},
            category_orders={"marcador": ["Ha marcado", "No ha marcado"]},
            hover_name="nombre_jugador",
            hover_data={"seleccion_nacional": True, "posicion_es": True, "goles": True,
                        "valor_mercado": ":.1f", "marcador": False},
            labels={"minutos_jugados": "Minutos jugados", "calificacion_media": "Calificación media",
                    "valor_mercado": "Valor (M€)", "marcador": "", "seleccion_nacional": "Selección",
                    "posicion_es": "Posición", "goles": "Goles"},
            size_max=40, opacity=0.7
        )
        fig_ej6.update_layout(template="plotly_white", legend_title_text="",
                                title="Minutos, calificación y valor de mercado (tamaño de la burbuja = valor)")
        st.plotly_chart(fig_ej6, width="stretch", key="ej6_burbujas")
        st.caption("Cada burbuja es un jugador: su tamaño es el valor de mercado y en rojo están los que han marcado.")

        # Sobre e infrarrendimiento: comparamos la nota con el valor de mercado entre jugadores con al menos 180 minutos (con menos minutos la nota depende de muy pocas actuaciones).
        #   - Sobrerrendimiento: nota en el 10 % más alto y valor en la mitad más baja
        #   - Infrarrendimiento: valor en el 10 % más alto y nota en el 25 % más bajo
        fiables_ej6 = vista_ej6[vista_ej6["minutos_jugados"] >= 180]
        if fiables_ej6.shape[0] >= 10:
            nota_alta = fiables_ej6["calificacion_media"].quantile(0.90)
            nota_baja = fiables_ej6["calificacion_media"].quantile(0.25)
            valor_alto = fiables_ej6["valor_mercado"].quantile(0.90)
            valor_bajo = fiables_ej6["valor_mercado"].quantile(0.50)

            columnas_ej6 = ["nombre_jugador", "seleccion_nacional", "posicion_es", "minutos_jugados",
                            "calificacion_media", "valor_mercado", "goles"]
            nombres_ej6 = {"nombre_jugador": "Jugador", "seleccion_nacional": "Selección", "posicion_es": "Posición",
                            "minutos_jugados": "Minutos", "calificacion_media": "Calificación",
                            "valor_mercado": "Valor (M€)", "goles": "Goles"}

            sobre_ej6 = fiables_ej6[(fiables_ej6["calificacion_media"] >= nota_alta)
                                    & (fiables_ej6["valor_mercado"] <= valor_bajo)]
            infra_ej6 = fiables_ej6[(fiables_ej6["valor_mercado"] >= valor_alto)
                                    & (fiables_ej6["calificacion_media"] <= nota_baja)]

            col3_ej6, col4_ej6 = st.columns(2)
            col3_ej6.caption("**Sobrerrendimiento**: nota ≥ " + str(round(nota_alta, 2))
                                + " y valor ≤ " + str(round(valor_bajo, 1)) + " M€")
            col3_ej6.dataframe(sobre_ej6.sort_values("calificacion_media", ascending=False)[columnas_ej6]
                                .rename(columns=nombres_ej6), hide_index=True)
            col4_ej6.caption("**Infrarrendimiento**: valor ≥ " + str(round(valor_alto, 1))
                                + " M€ y nota ≤ " + str(round(nota_baja, 2)))
            col4_ej6.dataframe(infra_ej6.sort_values("valor_mercado", ascending=False)[columnas_ej6]
                                .rename(columns=nombres_ej6), hide_index=True)



# ANÁLISIS 3. IMPACTO ARBITRAL

with tab_analisis3:
    st.header("Análisis 3. Impacto arbitral")

    # EJERCICIO 7. Tarjetas por partido según la ronda (box plot)
    st.subheader("7. Tarjetas por partido según la ronda")

    # Número de tarjetas (amarillas + rojas) de cada partido
    tarjetas_ej7 = eventos[eventos["tipo_evento"].isin(["Yellow Card", "Red Card"])]
    conteo_ej7 = tarjetas_ej7.groupby("index_partido")["tipo_evento"].count()

    # Partimos de la tabla de partidos para incluir también los partidos sin ninguna tarjeta (0)
    partidos_ej7 = partidos.reset_index()[["index_partido", "partido", "ronda_es", "arbitro_partido"]].copy()
    partidos_ej7["tarjetas"] = partidos_ej7["index_partido"].map(conteo_ej7).fillna(0).astype(int)

    fig_ej7 = px.box(
        partidos_ej7, x="ronda_es", y="tarjetas", points="all",
        category_orders={"ronda_es": orden_rondas},
        hover_name="partido", hover_data={"arbitro_partido": True, "ronda_es": False},
        labels={"ronda_es": "Ronda", "tarjetas": "Tarjetas por partido", "arbitro_partido": "Árbitro"}
    )
    fig_ej7.update_layout(template="plotly_white", title="Distribución del número de tarjetas por partido en cada ronda")
    st.plotly_chart(fig_ej7, width="stretch", key="ej7_box")

    resumen_ej7 = partidos_ej7.groupby("ronda_es").agg(
        partidos=("tarjetas", "count"), media=("tarjetas", "mean"), mediana=("tarjetas", "median"),
        maximo=("tarjetas", "max")
    ).reindex(orden_rondas).round(2).reset_index()
    st.caption("Cada punto es un partido (al pasar el ratón se ve cuál). Tercer puesto y final tienen un "
               "único partido, por lo que no forman una caja.")
    st.dataframe(resumen_ej7.rename(columns={"ronda_es": "Ronda", "partidos": "Partidos", "media": "Media",
                                             "mediana": "Mediana", "maximo": "Máximo"}), hide_index=True)


    # EJERCICIO 8. Índice de Intervención Arbitral
    st.subheader("8. Índice de Intervención Arbitral")

    # Puntos de cada tipo de evento. Los goles de la tanda de penaltis no cuentan: no son goles del partido.
    puntos_evento = {"Yellow Card": 1, "Red Card": 3, "VAR Review": 1, "Goal": 0.2}
    ev_ej8 = eventos[eventos["tipo_evento"].isin(list(puntos_evento.keys()))].copy()
    ev_ej8["puntos"] = ev_ej8["tipo_evento"].map(puntos_evento)
    indice_partido = ev_ej8.groupby("index_partido")["puntos"].sum()

    # Índice de cada partido (0 si no hubo ningún evento que puntúe)
    partidos_ej8 = partidos.reset_index()[["index_partido", "partido", "ronda_es", "seleccion_local",
                                           "seleccion_visitante", "arbitro_partido"]].copy()
    partidos_ej8["indice"] = partidos_ej8["index_partido"].map(indice_partido).fillna(0).round(1)
    # Un partido no tiene árbitro registrado: no se puede atribuir a nadie y se excluye
    partidos_ej8 = partidos_ej8[partidos_ej8["arbitro_partido"].notna()]

    col1_ej8, col2_ej8 = st.columns(2)
    filtro_ronda_ej8 = col1_ej8.multiselect("Ronda", orden_rondas, default=orden_rondas, key="ej8_ronda")
    filtro_sel_ej8 = col2_ej8.selectbox("Selección", ["Todas"] + selecciones, key="ej8_seleccion")

    vista_ej8 = partidos_ej8[partidos_ej8["ronda_es"].isin(filtro_ronda_ej8)]
    if filtro_sel_ej8 != "Todas":
        vista_ej8 = vista_ej8[(vista_ej8["seleccion_local"] == filtro_sel_ej8)
                              | (vista_ej8["seleccion_visitante"] == filtro_sel_ej8)]

    if vista_ej8.empty:
        st.info("No hay partidos con estos filtros.")
    else:
        # Media del índice de cada árbitro en los partidos filtrados
        medias_ej8 = vista_ej8.groupby("arbitro_partido", as_index=False).agg(
            indice=("indice", "mean"), partidos=("indice", "count")
        )
        medias_ej8["indice"] = medias_ej8["indice"].round(2)
        medias_ej8["partido"] = "Media de " + medias_ej8["partidos"].astype(str) + " partido(s)"
        medias_ej8["marca"] = "Media del árbitro"

        puntos_ej8 = vista_ej8[["arbitro_partido", "indice", "partido"]].copy()
        puntos_ej8["marca"] = "Partido arbitrado"

        # Una sola tabla con los partidos y las medias para dibujarlos en el mismo gráfico
        grafico_ej8 = pd.concat([puntos_ej8, medias_ej8[["arbitro_partido", "indice", "partido", "marca"]]])

        # Árbitros ordenados por su media: el más intervencionista arriba
        orden_arbitros = list(medias_ej8.sort_values("indice")["arbitro_partido"])

        fig_ej8 = px.scatter(
            grafico_ej8, x="indice", y="arbitro_partido", color="marca", symbol="marca",
            color_discrete_map={"Partido arbitrado": "#a8b2bd", "Media del árbitro": "#e63946"},
            symbol_map={"Partido arbitrado": "circle", "Media del árbitro": "diamond"},
            hover_name="partido",
            labels={"indice": "Índice de Intervención Arbitral", "arbitro_partido": "", "marca": "",
                    "partido": "Partido"}
        )
        fig_ej8.update_traces(marker_size=10)
        fig_ej8.update_yaxes(categoryorder="array", categoryarray=orden_arbitros)
        fig_ej8.update_layout(template="plotly_white", height=max(400, 22 * len(orden_arbitros)),
                              legend_title_text="", title="Índice de Intervención Arbitral por árbitro")
        st.plotly_chart(fig_ej8, width="stretch", key="ej8_arbitros")
        st.caption("Índice por partido: amarilla = 1, roja = 3, revisión VAR = 1, gol = 0,2. "
                   "Los puntos grises son los partidos de cada árbitro y el rombo rojo su media.")

    # Para cada selección: el árbitro más severo y el menos severo de los que le han pitado
    # (se usan todos los partidos, sin los filtros anteriores)
    por_seleccion = pd.concat([
        partidos_ej8.rename(columns={"seleccion_local": "seleccion"})[["seleccion", "arbitro_partido", "indice", "partido"]],
        partidos_ej8.rename(columns={"seleccion_visitante": "seleccion"})[["seleccion", "arbitro_partido", "indice", "partido"]]
    ])
    arbitro_seleccion = por_seleccion.groupby(["seleccion", "arbitro_partido"], as_index=False).agg(
        indice=("indice", "mean"), partidos=("indice", "count")
    )
    # Si dos árbitros empatan, se queda el primero por orden alfabético
    mas_severo = arbitro_seleccion.sort_values(["indice", "arbitro_partido"], ascending=[False, True])
    mas_severo = mas_severo.drop_duplicates(subset="seleccion", keep="first")
    menos_severo = arbitro_seleccion.sort_values(["indice", "arbitro_partido"], ascending=[True, True])
    menos_severo = menos_severo.drop_duplicates(subset="seleccion", keep="first")

    severidad_ej8 = mas_severo[["seleccion", "arbitro_partido", "indice"]].rename(columns={
        "arbitro_partido": "Árbitro más severo", "indice": "Índice (más severo)"}).merge(
        menos_severo[["seleccion", "arbitro_partido", "indice"]].rename(columns={
            "arbitro_partido": "Árbitro menos severo", "indice": "Índice (menos severo)"}),
        on="seleccion", how="left"
    ).rename(columns={"seleccion": "Selección"}).sort_values("Selección")

    st.caption("Árbitro más y menos severo para cada selección (todas las rondas)")
    if filtro_sel_ej8 != "Todas":
        st.dataframe(severidad_ej8[severidad_ej8["Selección"] == filtro_sel_ej8], hide_index=True)
    else:
        st.dataframe(severidad_ej8, hide_index=True)

    # Coincidencias: árbitros que son los más (o menos) severos para varias selecciones
    repetidos_mas = severidad_ej8["Árbitro más severo"].value_counts()
    repetidos_mas = repetidos_mas[repetidos_mas > 1]
    repetidos_menos = severidad_ej8["Árbitro menos severo"].value_counts()
    repetidos_menos = repetidos_menos[repetidos_menos > 1]

    texto_mas = ", ".join([arbitro + " (" + str(n) + ")" for arbitro, n in repetidos_mas.items()])
    texto_menos = ", ".join([arbitro + " (" + str(n) + ")" for arbitro, n in repetidos_menos.items()])
    st.caption("Coincidencias. Árbitros que son los más severos para varias selecciones: " + texto_mas
               + ". Árbitros que son los menos severos para varias selecciones: " + texto_menos + ".")

