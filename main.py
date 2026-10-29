
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import re

#Empezamos por el Apartado 1. 
#Como es solicitado en el PDF con las instrucciones del proyecto haremos un análisis general de todos los ficheros csv

# Lista de archivos CSV y sus separadores
archivos = [("2001eurocopa_fem_stats.csv", ","),("2026match_lineups.csv", ";"),("2026match_register.csv", ";"),("2026nationalteams.csv", ","),("2026player_stats.csv", ";"),("2026squads_and_players.csv", ";"),("index_referees.csv", ";"),("matches_mundial202.csv", ","),("matches_mundial2026.csv", ";"),("tournament_stages.csv", ","),("worldcup_venues.csv", ";")]

#creamos este diccionario por una cuestion de conveniencia, ya que para los siguientes aparatos en vez de volver a leer los ficheros, estos ya estarán guardados en el diccionario.
datasets = {}

for archivo, separador in archivos:

    df = pd.read_csv(archivo, sep=separador)

    
    datasets[archivo] = df

    print("\n====================================")
    print("DATASET:", archivo)
    print("====================================")

    print("\nDimensiones (filas, columnas):")
    print(df.shape)

    print("\nPrimeras 5 filas:")
    print(df.head())

    print("\nColumnas:")
    print(df.columns)


    print("\nInformación:")
    df.info()

    print("\nEstadísticas descriptivas:")
    print(df.describe(include="all"))

    print("\nValores nulos por columna:")
    print(df.isnull().sum())

    print("\nNúmero de filas duplicadas:")
    print(df.duplicated().sum())


# Apartado 2
# Creación de las variables de tipo dataframe

partidos = datasets["matches_mundial2026.csv"].copy()

eventos = datasets["2026match_register.csv"].copy()

jugadores = datasets["2026player_stats.csv"].copy()


#Apartado 3
#La dificultad de este apartado se basa en que las variables no proceden de un único dataframe si no que son un "merge" de varios
#Debido a esto deberemos hacer varias variables auxiliares para poder crear las variables

# Las variables auxiliares
selecciones = datasets["2026nationalteams.csv"]
estadios = datasets["worldcup_venues.csv"]
rondas = datasets["tournament_stages.csv"]
arbitros = datasets["index_referees.csv"]
plantillas = datasets["2026squads_and_players.csv"]

#hacemos esto para evitar que haya duplicados y que merge dé error
selecciones = selecciones.drop_duplicates(subset="team_id")
estadios = estadios.drop_duplicates(subset="venue_id")
rondas = rondas.drop_duplicates(subset="stage_id")
arbitros = arbitros.drop_duplicates(subset="referee_id")



#Para aclararnos separaremos el proceso en varibales
#PARTIDOS
partidos = partidos.merge( rondas[["stage_id", "stage_name"]], on="stage_id", how="left" )
partidos = partidos.merge( estadios[["venue_id", "stadium_name", "city", "country"]], on="venue_id", how="left" )
partidos = partidos.merge( selecciones[["team_id", "team_name"]].rename(columns={ "team_id": "home_team_id", "team_name": "seleccion_local" }), on="home_team_id", how="left")
partidos = partidos.merge( selecciones[["team_id", "team_name"]].rename(columns={ "team_id": "away_team_id", "team_name": "seleccion_visitante" }), on="away_team_id", how="left" )
partidos = partidos.merge( arbitros[["referee_id", "name"]], on="referee_id", how="left" )

partidos["prorroga"] = partidos["result_type"].replace({ "Regular": "NO", "AET": "SI", "Penalties": "SI" })


partidos = partidos.rename(columns={ "date": "fecha_partido", "stage_name": "ronda", "stadium_name": "estadio", "city": "ciudad_partido", "country": "pais_partido", "home_score": "marcador_local", "away_score": "marcador_visitante", "home_penalty_score": "penalty_local", "away_penalty_score": "penalty_visitante", "name": "arbitro_partido" })


partidos = partidos.set_index("match_id")
partidos.index.name = "index_partido"

partidos = partidos[[ "fecha_partido", "ronda", "estadio", "ciudad_partido", "pais_partido", "seleccion_local", "seleccion_visitante", "marcador_local", "marcador_visitante", "prorroga", "penalty_local", "penalty_visitante", "arbitro_partido" ]]

# EVENTOS
eventos = eventos.merge(plantillas[["player_id", "player_name"]],on="player_id", how="left")
eventos = eventos.merge(selecciones[["team_id", "team_name"]],on="team_id", how="left")
eventos = eventos.rename(columns={ "minute": "minuto_evento", "match_id": "index_partido", "player_name": "nombre_jugador", "event_type": "tipo_evento", "team_name": "seleccion_evento" })
eventos = eventos.set_index("event_id")
eventos.index.name = "index_evento"
eventos = eventos[[ "minuto_evento", "index_partido", "nombre_jugador", "tipo_evento", "seleccion_evento" ]]


# JUGADORES

jugadores = jugadores.drop(columns=["player_name"])
jugadores = jugadores.merge( plantillas[[ "player_id", "player_name", "club_team", "market_value_eur" ]], on="player_id", how="left" )
jugadores = jugadores.merge(selecciones[["team_id", "team_name"]],on="team_id", how="left")
partidos_originales = datasets["matches_mundial2026.csv"]
locales = partidos_originales[["match_id", "home_team_id"]].rename(columns={"home_team_id": "team_id"})
visitantes = partidos_originales[["match_id", "away_team_id"]].rename(columns={"away_team_id": "team_id"})
todos = pd.concat([locales, visitantes])
conteo = todos.groupby("team_id")["match_id"].nunique()
jugadores["partidos_seleccion"] = jugadores["team_id"].map(conteo)
jugadores = jugadores.rename(columns={ "team_name": "seleccion_nacional", "club_team": "club_jugador", "market_value_eur": "valor_mercado", "position": "posicion", "matches_played": "partidos_jugados", "minutes_played": "minutos_jugados", "goals": "goles", "assists": "asistencias", "shots": "tiros", "yellow_cards": "tarjetas_amarillas", "red_cards": "tarjetas_rojas", "saves": "paradas", "goals_conceded": "goles_concedidos", "average_rating": "calificacion_media" })
jugadores = jugadores.set_index("player_name")
jugadores.index.name = "nombre_jugador"
jugadores = jugadores[[ "seleccion_nacional", "club_jugador", "partidos_seleccion", "posicion", "valor_mercado", "partidos_jugados", "minutos_jugados", "goles", "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas", "paradas", "goles_concedidos", "calificacion_media" ]]

#Ahora lo último que falta en este apartado es convertir cada columna a su respectivo tipo de dato.
#Para hacerlo más rápido crearé listas con cada tipo de dato para cada variable (partidos,eventos,jugadores) y así evitaré al grupo trabajo



# PARTIDOS
columnas_texto = ["fecha_partido", "ronda", "estadio","ciudad_partido", "pais_partido","seleccion_local", "seleccion_visitante","prorroga", "arbitro_partido"]
partidos[columnas_texto] = partidos[columnas_texto].astype("string")
columnas_enteras = ["marcador_local", "marcador_visitante","penalty_local", "penalty_visitante"]
partidos[columnas_enteras] = partidos[columnas_enteras].astype("Int64")


# EVENTOS
eventos[["minuto_evento", "index_partido"]] = eventos[["minuto_evento", "index_partido"]].astype("Int64")
eventos[["nombre_jugador", "tipo_evento", "seleccion_evento"]] = eventos[["nombre_jugador", "tipo_evento", "seleccion_evento"]].astype("string")


# JUGADORES
jugadores[["seleccion_nacional", "club_jugador", "posicion"]] = jugadores[["seleccion_nacional", "club_jugador", "posicion"]].astype("string")
columnas_enteras = [ "partidos_seleccion", "partidos_jugados", "minutos_jugados", "goles", "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas", "paradas", "goles_concedidos" ]
jugadores[columnas_enteras] = jugadores[columnas_enteras].astype("Int64")
jugadores[["valor_mercado", "calificacion_media"]] = jugadores[["valor_mercado", "calificacion_media"]].astype("float64")



# Apartado 4.
#LLegamos quizás a la parte más subjetiva del trabajo hasta ahora. De momento solo nos habiamos dedicado a hacer cosas ciertamente macanicas
#,sin embargo ahora empezamos con la limpieza de datos, esto nos requiere tener un conocimiento previo de los datos para poder decidir como 
#limpiarlos ya que dependiendo del dato los nulos, repetidos, etc se deben tratar de forma diferente.


# Grafico 1: Distribución del valor de mercado
#Este grafico nos ayuda a identificar si hay un conjunto de valores sospechosos


plt.figure(figsize=(9, 5))

sns.histplot(data=jugadores.reset_index(drop=True),x="valor_mercado",bins=30)

plt.title("Distribución del valor de mercado")
plt.xlabel("Valor de mercado (millones de euros)")
plt.ylabel("Número de jugadores")

plt.show()


# Grafico 2: Distribución de las calificaciones

plt.figure(figsize=(7, 5))

sns.boxplot(data=jugadores.reset_index(drop=True),y="calificacion_media")

plt.title("Distribución de las calificaciones")
plt.ylabel("Calificación media")

plt.show()



#Gráfico de valores nulos por columna

nulos = pd.concat([partidos.isna().sum().rename("partidos"),eventos.isna().sum().rename("eventos"),jugadores.isna().sum().rename("jugadores")], axis=1)

# Convertir la tabla a un formato adecuado
nulos = nulos.stack().reset_index()
nulos.columns = ["columna", "dataframe", "nulos"]

# Mostrar únicamente las columnas con nulos
nulos = nulos[nulos["nulos"] > 0].copy()

# Nombre para identificar cada columna y DataFrame
nulos["variable"] = nulos["dataframe"] + " - " + nulos["columna"]

plt.figure(figsize=(11, 7))

sns.barplot(data=nulos,x="nulos",y="variable")

plt.title("Valores nulos por columna")
plt.xlabel("Número de valores nulos")
plt.ylabel("Columna")

plt.tight_layout()
plt.show()
print("En este gráfico podemos observar que los valores nulos son muy abundates en goles en paradas y goles concedidos pero esto no es alarmante ya que pertenece a los porteros y es normal que los jugadores de campo no tengan ese tipo de estadisticas")
print("Tampoco es alarmante el hecho de que haya jugadores sin media que no hayan jugado ya que estos no tienen una media evaluable")
print("Los demás datos con valores nulos si que seran estudiados en los siguientes apartados")

#ANALISIS PREVIO DE LOS DATOS
for nombre, df in [("partidos", partidos),("eventos", eventos),("jugadores", jugadores)]:
    print("\nDATAFRAME:", nombre)

    print("\nDimensiones:")
    print(df.shape)

    print("\nValores nulos:")
    print(df.isna().sum())

    print("\nDuplicados exactos:")
    print(df.reset_index().duplicated().sum())

    print("\nÍndices repetidos:")
    print(df.index.duplicated().sum())

    print("\nEstadísticas:")
    print(df.describe(include="all"))

#DUPLICADOS
# Normalmente cuando tenemos duplicados perfectos, donde incluso el mismo índice es igual los eliminariamos. Sin embargo, si analizamos estos datasets,
#podemos observar que a solo una de las tres variables se le pueden quitar los duplicados perfectos, y esa es partidos, ya que es imposible que haya dos iguales pues los identificadores de partidos son únicos.
#Por otro lado, en ninguna de las otras dos se puede afirmar con total cereteza que dos mismos registros son imposibles, ya que si bien es muy improbable que dos jugadores tengan los mismos datos o que haya dos eventos identicos, no es imposible.

# Por ello, aquí solo eliminaremos los duplicados de partidos. Además si vemos en analisis previo no existen dos jugadores identicos.
duplicados_partidos = partidos.reset_index().drop_duplicates().set_index("index_partido")


# NORMALIZACION DE LAS CATEGORIAS

#Evitamos que un mismo pais esten escritos de diferente manera
partidos["pais_partido"] = (partidos["pais_partido"].str.strip().str.upper())

# Eliminamos cualquier posible espacio innecesario
partidos["ronda"] = partidos["ronda"].str.strip()

# Considereamos tambien que podemos eliminar los eventos que no tienen ciertos datos que, sin ella, la fila es inservible.
eventos = eventos.dropna(subset=["index_partido", "nombre_jugador", "tipo_evento"])

# Reemplazamos los nulos con 0 en penaltis
partidos["penalty_local"] = (partidos["penalty_local"].fillna(0).astype("Int64"))

partidos["penalty_visitante"] = (partidos["penalty_visitante"].fillna(0).astype("Int64"))


#Si vemos un jugador que no ha jugado podemos poner todas sus estadisticas nulas como 0
sin_jugar = jugadores["partidos_jugados"] == 0
columnas_recuento = ["goles","asistencias","tiros","tarjetas_amarillas","tarjetas_rojas"]

jugadores.loc[sin_jugar, columnas_recuento] = (jugadores.loc[sin_jugar, columnas_recuento].fillna(0))
#Aquí podemos observar si hay algún jugador sin valor de mercado
jugador_sin_valor=jugadores.loc[(jugadores["valor_mercado"]==0),["valor_mercado","seleccion_nacional"]]
# Nos metemos ahora en anomalias. Si vemos que jugadores tienen más tiros que goles o califiaciones sin jugar lo marcamos como anomalo.
anomalias_tiros = jugadores[jugadores["goles"] > jugadores["tiros"]]

print("\nJugadores con más goles que tiros:")
print(anomalias_tiros[["goles", "tiros"]])

# Calificaciones de cero en jugadores que sí participaron
anomalias_calificaciones = jugadores[(jugadores["minutos_jugados"] > 0) &(jugadores["calificacion_media"] == 0)]
jugadores_extraños= jugadores[(jugadores["partidos_jugados"] > 0) & (jugadores["calificacion_media"].isna())]
print("\nCalificaciones sospechosas:")
print(anomalias_calificaciones[["minutos_jugados", "calificacion_media"]])
print(jugadores_extraños[["minutos_jugados","calificacion_media"]])
print("Aquí podemos observar dos grados de sospechosidad. Una comprensible como que jugadores con pocos minutos tengas media cero y otra incompreesible como que jugadores con muchos minutos tengan media nula")
#Desde nuestro punto de vista no tenemos suficiente información como para tratar este tipo de anomalias, por ello simplemente las dejamos indicadas
print("\nDimensiones después de la limpieza:")
print("Partidos:", partidos.shape)
print("Eventos:", eventos.shape)
print("Jugadores:", jugadores.shape)

print("\nNulos restantes en jugadores:")
print(jugadores.isna().sum())
print("\n Jugador sin valor de mercado")
print(jugador_sin_valor)


# Apartado 5.
# Identificación y exclusión de valores anómalos en el DataFrame eventos.
# Seguimos el flujo visto en clase: primero perfilar los datos, después definir reglas de dominio
# y de coherencia, y por último decidir qué registros se excluyen.

print("\n====================================")
print("APARTADO 5: ANOMALÍAS EN EVENTOS")
print("====================================")

print("\nRegistros de eventos antes de excluir anomalías:", eventos.shape[0])

# 5.1 Perfilado: qué tipos de evento y qué minutos aparecen
print("\nTipos de evento presentes:")
print(eventos["tipo_evento"].value_counts(dropna=False))

print("\nEstadísticas de minuto_evento:")
print(eventos["minuto_evento"].describe())

# Vemos que la revisión del VAR aparece con dos etiquetas distintas ("VAR Review" y "Review VAR").
# Es el mismo tipo de evento escrito de dos formas, así que lo unificamos (primero formato, luego significado).
eventos["tipo_evento"] = eventos["tipo_evento"].str.strip()
eventos["tipo_evento"] = eventos["tipo_evento"].replace("Review VAR", "VAR Review")

# Para aplicar las reglas necesitamos saber si cada partido tuvo prórroga y tanda de penaltis.
# La prórroga ya está en partidos; la tanda de penaltis la sacamos de result_type del dataset original.
info_partidos = datasets["matches_mundial2026.csv"][["match_id", "result_type"]].drop_duplicates(subset="match_id")
info_partidos = info_partidos.rename(columns={"match_id": "index_partido"})

prorroga_partido = partidos.reset_index()[["index_partido", "prorroga"]].drop_duplicates(subset="index_partido")
info_partidos = info_partidos.merge(prorroga_partido, on="index_partido", how="left")

# Añadimos esta información a cada evento SIN modificar el DataFrame eventos
eventos_aux = eventos.reset_index().merge(info_partidos, on="index_partido", how="left")
eventos_aux = eventos_aux.set_index("index_evento")

# 5.2 Reglas de dominio y de coherencia
# Catálogo de tipos de evento permitidos
tipos_validos = ["Goal", "Assist", "Yellow Card", "Red Card", "Penalty Shootout Goal", "Penalty Shootout Miss", "VAR Review"]
es_tanda = eventos_aux["tipo_evento"].isin(["Penalty Shootout Goal", "Penalty Shootout Miss"])
tiene_minuto = eventos_aux["minuto_evento"].notna()

# Regla 1: el tipo de evento debe pertenecer al catálogo
regla_tipo = ~eventos_aux["tipo_evento"].isin(tipos_validos)

# Regla 2: un minuto de juego no puede ser negativo ni cero 
regla_minuto_negativo = tiene_minuto & (eventos_aux["minuto_evento"] < 1)

# Regla 3: el partido dura como máximo 120 minutos. En el dataset la tanda de
# penaltis se registra con el minuto 121 por convención, así que solo se admite 121 en eventos de tanda.
regla_minuto_alto = tiene_minuto & ~es_tanda & (eventos_aux["minuto_evento"] > 120)
regla_minuto_tanda = tiene_minuto & es_tanda & (eventos_aux["minuto_evento"] != 121)

# Regla 4: si el partido no tuvo prórroga, el evento no puede pasar del 90 más el descuento.
# Tomamos 10 minutos como descuento máximo razonable (90 + 10 = 100).
regla_sin_prorroga = tiene_minuto & (eventos_aux["prorroga"] == "NO") & (eventos_aux["minuto_evento"] > 100)

# Regla 5: solo puede haber eventos de tanda de penaltis en partidos que se decidieron por penaltis
regla_tanda_sin_penaltis = es_tanda & (eventos_aux["result_type"] != "Penalties")

reglas = {
    "tipo fuera del catálogo": regla_tipo,
    "minuto negativo o cero": regla_minuto_negativo,
    "minuto mayor que 120": regla_minuto_alto,
    "tanda de penaltis con minuto distinto de 121": regla_minuto_tanda,
    "minuto > 100 en partido sin prórroga": regla_sin_prorroga,
    "tanda de penaltis en partido sin penaltis": regla_tanda_sin_penaltis
}

print("\nRegistros que incumplen cada regla:")
for nombre, incumple in reglas.items():
    print(nombre, ":", incumple.sum())

anomalo = regla_tipo | regla_minuto_negativo | regla_minuto_alto | regla_minuto_tanda | regla_sin_prorroga | regla_tanda_sin_penaltis

# Guardamos aparte los eventos anómalos para poder revisarlos (registro de lo excluido)
eventos_anomalos = eventos_aux[anomalo]
print("\nEventos anómalos que se excluyen:")
print(eventos_anomalos[["minuto_evento", "index_partido", "tipo_evento", "prorroga", "result_type"]])

# Usamos .values porque eventos y eventos_aux tienen las mismas filas en el mismo orden
eventos = eventos[~anomalo.values]

# Regla 6: el identificador de evento es único, así que un index_evento repetido es una carga duplicada.
# Tras quitar los minutos imposibles, las repeticiones que quedan son copias exactas del mismo evento.
print("\nÍndices de evento repetidos tras excluir anomalías:", eventos.index.duplicated().sum())
print("De ellos, duplicados exactos:", eventos.reset_index().duplicated().sum())
eventos = eventos[~eventos.index.duplicated(keep="first")]

# Comprobación informativa: asistencias sin gol del mismo equipo en el mismo minuto.
# En la mayoría de casos el gol asociado tiene el minuto vacío, por eso no se pueden descartar.
goles_ev = eventos[eventos["tipo_evento"] == "Goal"][["index_partido", "minuto_evento", "seleccion_evento"]].drop_duplicates()
goles_ev["hay_gol"] = "SI"
asistencias_ev = eventos[eventos["tipo_evento"] == "Assist"].reset_index()
asistencias_ev = asistencias_ev.merge(goles_ev, on=["index_partido", "minuto_evento", "seleccion_evento"], how="left")
print("\nAsistencias sin gol asociado en el mismo minuto (solo se señalan):")
print(asistencias_ev[asistencias_ev["hay_gol"].isna()][["index_evento", "index_partido", "minuto_evento", "seleccion_evento"]])

print("\nRegistros de eventos tras excluir anomalías:", eventos.shape[0])
print("Eventos sin minuto (se imputarán en el apartado 7):", eventos["minuto_evento"].isna().sum())
print("\nTipos de evento tras la limpieza:")
print(eventos["tipo_evento"].value_counts())

# Apartado 6.
# Homogeneización de la columna fecha_partido con expresiones regulares.
# La fecha aparece en muchos formatos distintos. Para cada registro identificamos qué patrón cumple
# (re.fullmatch valida la cadena entera) y con los grupos de captura reconstruimos día, mes y año.

print("\n====================================")
print("APARTADO 6: FECHAS DE LOS PARTIDOS")
print("====================================")

print("\nFormatos distintos encontrados en fecha_partido:")
print(partidos["fecha_partido"].unique())

# Diccionario de patrones
patrones_fecha = {
    "dd/mm/aaaa o mm/dd/aaaa": r"(\d{2})/(\d{2})/(\d{4})",          # 11/06/2026 o 06/12/2026
    "mm-dd-aaaa": r"(\d{2})-(\d{2})-(\d{4})",                         # 06-15-2026
    "dd.mm.aaaa": r"(\d{2})\.(\d{2})\.(\d{4})",                       # 14.06.2026
    "aaaa-mm-ddThh:mm:ssZ": r"(\d{4})-(\d{2})-(\d{2})T[\d:]+Z",       # 2026-06-13T19:00:00Z
    "aaaammdd": r"(\d{4})(\d{2})(\d{2})",                             # 20260614
    "dd-mes-aa": r"(\d{2})-([a-zA-Z]{3})-(\d{2})",                    # 13-jun-26
    "dd Month aaaa": r"(\d{1,2}) ([a-zA-Z]+) (\d{4})",                # 12 June 2026
    "Month dd, aaaa": r"([a-zA-Z]+) (\d{1,2}), (\d{4})",              # June 13, 2026
    "Mes dd aaaa": r"([a-zA-Z]{3}) (\d{1,2}) (\d{4})",                # Jun 14 2026
    "dd de mes de aaaa": r"(\d{1,2}) de ([a-zA-Z]+) de (\d{4})"       # 14 de junio de 2026
}

# Las tres primeras letras del mes (en inglés o en español) identifican el número de mes
meses = {
    "jan": "01", "ene": "01", "feb": "02", "mar": "03", "apr": "04", "abr": "04",
    "may": "05", "jun": "06", "jul": "07", "aug": "08", "ago": "08", "sep": "09",
    "oct": "10", "nov": "11", "dec": "12", "dic": "12"
}


def identificar_patron(fecha):
    # Devuelve el nombre del primer patrón que describe la cadena completa
    for nombre, patron in patrones_fecha.items():
        if re.fullmatch(patron, fecha):
            return nombre
    return "desconocido"


def reconstruir_fecha(fecha):
    # Devuelve la fecha como texto dd/mm/aaaa a partir de los grupos de captura del patrón
    nombre = identificar_patron(fecha)
    if nombre == "desconocido":
        return pd.NA

    m = re.fullmatch(patrones_fecha[nombre], fecha)

    if nombre == "dd/mm/aaaa o mm/dd/aaaa":
        # El Mundial se jugó en junio (06) y julio (07). Si el segundo número es 06 o 07 es el mes
        # (dd/mm/aaaa); si no lo es, el mes va primero (mm/dd/aaaa), como en 06/12/2026 o 07/04/2026.
        if m.group(2) in ["06", "07"]:
            dia, mes, anio = m.group(1), m.group(2), m.group(3)
        else:
            dia, mes, anio = m.group(2), m.group(1), m.group(3)
    elif nombre == "mm-dd-aaaa":
        mes, dia, anio = m.group(1), m.group(2), m.group(3)
    elif nombre == "dd.mm.aaaa":
        dia, mes, anio = m.group(1), m.group(2), m.group(3)
    elif nombre in ["aaaa-mm-ddThh:mm:ssZ", "aaaammdd"]:
        anio, mes, dia = m.group(1), m.group(2), m.group(3)
    elif nombre == "dd-mes-aa":
        dia, mes, anio = m.group(1), meses[m.group(2).lower()[:3]], "20" + m.group(3)
    elif nombre in ["dd Month aaaa", "dd de mes de aaaa"]:
        dia, mes, anio = m.group(1), meses[m.group(2).lower()[:3]], m.group(3)
    else:
        # "Month dd, aaaa" y "Mes dd aaaa": primero el mes y después el día
        mes, dia, anio = meses[m.group(1).lower()[:3]], m.group(2), m.group(3)

    # Día con dos cifras (3 -> 03)
    if len(dia) == 1:
        dia = "0" + dia

    return dia + "/" + mes + "/" + anio


fechas_texto = partidos["fecha_partido"].str.strip()

# Patrón identificado en cada registro
patron_fecha = fechas_texto.apply(identificar_patron)
print("\nPatrón identificado por registro:")
print(patron_fecha.value_counts())

# Reconstrucción y conversión al tipo fecha
partidos["fecha_partido"] = pd.to_datetime(fechas_texto.apply(reconstruir_fecha), format="%d/%m/%Y")

# Comprobaciones: no debe quedar ninguna fecha sin reconstruir y todas deben estar dentro del Mundial
# (del 11 de junio al 19 de julio de 2026)
print("\nFechas sin reconstruir:", partidos["fecha_partido"].isna().sum())
fuera_mundial = ~partidos["fecha_partido"].between("2026-06-11", "2026-07-19")
print("Fechas fuera del periodo del Mundial:", fuera_mundial.sum())
print("\nFecha más temprana y más tardía por ronda:")
print(partidos.groupby("ronda").agg(primera=("fecha_partido", "min"), ultima=("fecha_partido", "max")).sort_values("primera"))

# Apartado 7.
# Imputación de los datos faltantes con las técnicas indicadas en el enunciado.

print("\n====================================")
print("APARTADO 7: IMPUTACIÓN DE DATOS")
print("====================================")

# 7.1 valor_mercado: Imputación por la Media de los jugadores de la misma Selección.
# En el apartado 4 se detectó un jugador con valor de mercado 0. Un jugador de un Mundial no vale 0 €,
# así que lo tratamos como un centinela (codifica "sin dato") y lo pasamos a nulo antes de imputar.
jugadores.loc[jugadores["valor_mercado"] == 0, "valor_mercado"] = pd.NA
print("\nNulos en valor_mercado antes de imputar:", jugadores["valor_mercado"].isna().sum())

# Media del valor de mercado de cada selección
media_valor_seleccion = jugadores.groupby("seleccion_nacional")["valor_mercado"].mean()

# Asignamos a cada jugador la media de su selección y rellenamos solo los nulos
valor_imputado = jugadores["seleccion_nacional"].map(media_valor_seleccion)
jugadores["valor_mercado"] = jugadores["valor_mercado"].fillna(valor_imputado).round(2)
print("Nulos en valor_mercado después de imputar:", jugadores["valor_mercado"].isna().sum())


# 7.2 calificacion_media: Imputación por Regresión.
# Las calificaciones 0 corresponden a jugadores que solo jugaron 1 o 2 minutos: es otro centinela
# ("sin calificación"), no una nota real, así que también se tratan como nulos.
# Solo se imputan los jugadores que han jugado algún partido: un jugador sin minutos no tiene una
# calificación evaluable (criterio ya adoptado en el apartado 4), por lo que su nulo se conserva.
jugadores.loc[jugadores["calificacion_media"] == 0, "calificacion_media"] = pd.NA

es_portero = jugadores["posicion"] == "GK"
ha_jugado = jugadores["partidos_jugados"] > 0
sin_nota = jugadores["calificacion_media"].isna()

print("\nNulos en calificacion_media antes de imputar:", sin_nota.sum())
print("De ellos, jugadores que han jugado (se imputan):", (sin_nota & ha_jugado).sum())

# Variable auxiliar con las estadísticas en tipo decimal para poder calcular correlaciones
stats = jugadores[["goles", "asistencias", "tarjetas_amarillas", "tarjetas_rojas", "paradas", "goles_concedidos", "calificacion_media"]].astype("float64")
# Variable derivada: participaciones de gol (goles + asistencias)
stats["goles_mas_asistencias"] = stats["goles"] + stats["asistencias"]

# Correlación de cada estadística con la calificación, separando porteros y jugadores de campo
print("\nCorrelación con la calificación (jugadores de campo):")
print(stats[~es_portero][["goles", "asistencias", "goles_mas_asistencias", "tarjetas_amarillas", "tarjetas_rojas", "calificacion_media"]].corr()["calificacion_media"])
print("\nCorrelación con la calificación (porteros):")
print(stats[es_portero][["paradas", "goles_concedidos", "tarjetas_amarillas", "tarjetas_rojas", "calificacion_media"]].corr()["calificacion_media"])

# Elegimos para cada grupo la variable con mayor correlación:
#  - Jugadores de campo: goles + asistencias (r ≈ 0.53, mayor que goles o asistencias por separado).
#    Las tarjetas apenas tienen correlación, por lo que no aportan a la regresión.
#  - Porteros: paradas (r ≈ 0.49). Goles concedidos y tarjetas tienen una correlación muy baja.
grupos = [
    ("jugadores de campo", ~es_portero, "goles_mas_asistencias"),
    ("porteros", es_portero, "paradas")
]

for nombre, mascara, variable in grupos:
    # Datos conocidos del grupo con los que se ajusta la recta
    conocidos = stats[mascara & ~sin_nota]

    # Regresión lineal simple: calificacion = ordenada + pendiente * variable
    pendiente = conocidos[variable].cov(conocidos["calificacion_media"]) / conocidos[variable].var()
    ordenada = conocidos["calificacion_media"].mean() - pendiente * conocidos[variable].mean()
    print("\nRecta de regresión", nombre, ": calificacion =", round(ordenada, 3), "+", round(pendiente, 3), "*", variable)

    # Imputamos solo los jugadores del grupo que han jugado y no tienen nota
    a_imputar = mascara & ha_jugado & sin_nota
    prediccion = (ordenada + pendiente * stats.loc[a_imputar, variable]).round(2)
    jugadores.loc[a_imputar, "calificacion_media"] = prediccion
    print("Jugadores imputados:", a_imputar.sum())

print("\nNulos en calificacion_media después de imputar (jugadores sin minutos):", jugadores["calificacion_media"].isna().sum())
print("Rango de calificaciones:", jugadores["calificacion_media"].min(), "-", jugadores["calificacion_media"].max())


# 7.3 minuto_evento: Imputación por Interpolación con los eventos previos y posteriores del mismo partido.
# El index_evento sigue el orden en que ocurrieron los eventos, así que ordenamos por él.
# Usamos la interpolación local más simple vista en clase: la media del valor anterior y el siguiente.
# Agrupando por partido, el anterior y el siguiente siempre son del mismo partido.
eventos = eventos.sort_index()
print("\nNulos en minuto_evento antes de imputar:", eventos["minuto_evento"].isna().sum())

minuto_anterior = eventos.groupby("index_partido")["minuto_evento"].ffill()
minuto_siguiente = eventos.groupby("index_partido")["minuto_evento"].bfill()
minuto_interpolado = (minuto_anterior + minuto_siguiente) / 2

# Si el evento sin minuto es el primero o el último con dato de su partido, no hay valor a los dos lados
# para interpolar; en ese caso tomamos el único evento cercano disponible del mismo partido.
minuto_interpolado = minuto_interpolado.fillna(minuto_anterior).fillna(minuto_siguiente)

eventos["minuto_evento"] = eventos["minuto_evento"].fillna(minuto_interpolado.round()).astype("Int64")
print("Nulos en minuto_evento después de imputar:", eventos["minuto_evento"].isna().sum())

# Apartado 8.
# Exportación de los tres DataFrames a Excel (con su índice: index_partido, index_evento, nombre_jugador).

print("\n====================================")
print("APARTADO 8: EXPORTACIÓN")
print("====================================")

for nombre, df in [("partidos", partidos), ("eventos", eventos), ("jugadores", jugadores)]:
    print("\n", nombre, df.shape)
    print(df.dtypes)

partidos.to_excel("partidosWC26.xlsx")
eventos.to_excel("eventosWC26.xlsx")
jugadores.to_excel("jugadoresWC2026.xlsx")

print("\nArchivos exportados: partidosWC26.xlsx, eventosWC26.xlsx y jugadoresWC2026.xlsx")