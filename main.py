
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


print("\nPARTIDOS:")
print(partidos.head())
print(partidos.shape)

print("\nEVENTOS:")
print(eventos.head())
print(eventos.shape)

print("\nJUGADORES:")
print(jugadores.head())
print(jugadores.shape)
