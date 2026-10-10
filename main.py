
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt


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
