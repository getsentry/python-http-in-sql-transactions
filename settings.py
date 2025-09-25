DSN = ""

PG_HOST = "localhost"
PG_USER = "postgres"
PG_PASSWORD = "sentry"
PG_NAME = "postgres"

PG_CONNECTION_URI = "postgresql://{}:{}@{}/{}".format(
    PG_USER, PG_PASSWORD, PG_HOST, PG_NAME
)

MONGO_CONNECTION_URI = "mongodb://localhost:27017"
