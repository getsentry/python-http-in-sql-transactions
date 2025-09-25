import sentry_sdk
from sentry_sdk.integrations.asyncpg import AsyncPGIntegration
from sentry_sdk import start_transaction
from settings import DSN, PG_HOST, PG_USER, PG_PASSWORD, PG_NAME, PG_CONNECTION_URI

import datetime
import asyncio

import requests

from asyncpg import connect, Connection

# 1. _wrap_execute
# 2. _wrap_connection_method
# 3. _wrap_cursor_creation
# 4. _wrap_connect_addr

async def create_users_table():
    conn = await connect(PG_CONNECTION_URI)
    await conn.execute("DROP TABLE IF EXISTS users")
    await conn.execute(
        """
            CREATE TABLE users(
                id serial PRIMARY KEY,
                name text,
                password text,
                dob date
            )
        """
    )

async def insert_user():
    with start_transaction(name="test_transaction", sampled=True):
        conn: Connection = await connect(PG_CONNECTION_URI)

        await conn.execute(
            "INSERT INTO users(name, password, dob) VALUES ('Alice', 'secret', '1990-12-25')",
        )

        await conn.close()


async def cursor():
    conn: Connection = await connect(PG_CONNECTION_URI)

    await conn.executemany(
        "INSERT INTO users(name, password, dob) VALUES($1, $2, $3)",
        [
            ("Bob", "secret_pw", datetime.date(1984, 3, 1)),
            ("Alice", "pw", datetime.date(1990, 12, 25)),
        ],
    )

    with start_transaction(name="test_transaction", sampled=True):
        async with conn.transaction():
            requests.get("https://www.example.com")
            # Postgres requires non-scrollable cursors to be created
            # and used in a transaction.
            async for record in conn.cursor(
                "SELECT * FROM users WHERE dob > $1", datetime.date(1970, 1, 1)
            ):
                print(record)

    await conn.close()


async def clean_pg():
    # Create the test database if it doesn't exist
    default_conn = await connect(
        "postgresql://{}:{}@{}".format(PG_USER, PG_PASSWORD, PG_HOST)
    )
    try:
        # Check if database exists, create if not
        result = await default_conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1", PG_NAME
        )
        if not result:
            await default_conn.execute(f'CREATE DATABASE "{PG_NAME}"')
    finally:
        await default_conn.close()

    # Now connect to our test database and set up the table
    conn = await connect(PG_CONNECTION_URI)
    await conn.execute("DROP TABLE IF EXISTS users")
    await conn.execute(
        """
            CREATE TABLE users(
                id serial PRIMARY KEY,
                name text,
                password text,
                dob date
            )
        """
    )
    await conn.close()

async def async_main():
    sentry_sdk.init(
        dsn = DSN,
        debug = True,
        integrations=[AsyncPGIntegration()],
        traces_sample_rate=1.0,
    )

    await create_users_table()
    await insert_user()
    await clean_pg()
    await cursor()
    await clean_pg()

def main():
    asyncio.run(async_main())

if __name__ == '__main__':
    main()
