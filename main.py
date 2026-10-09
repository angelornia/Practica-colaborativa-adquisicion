
import pandas as pd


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
