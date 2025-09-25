import sentry_sdk
from sentry_sdk.integrations.pymongo import PyMongoIntegration
from sentry_sdk import start_transaction
from settings import DSN, MONGO_CONNECTION_URI

import asyncio

import requests

from pymongo import AsyncMongoClient
from pymongo import MongoClient

# 1. CommandTracer.started
# 2. CommandTracer.failed
# 3. CommandTracer.succeeded

def test():
    connection = MongoClient(MONGO_CONNECTION_URI)

    with start_transaction():
        list(
            connection["test_db"]["test_collection"].find({"foobar": 1})
        )  # force query execution
        connection["test_db"]["test_collection"].insert_one({"foo": 2})
        # try:
        #     connection["test_db"]["erroneous"].insert_many([{"bar": 3}, {"baz": 4}])
        #     pytest.fail("Request should raise")
        # except Exception:
        #     pass

async def query_movie():
    client = AsyncMongoClient(MONGO_CONNECTION_URI)

    try:
        database = client.get_database("sample_mflix")
        movies = database.get_collection("movies")

        session = client.start_session()
        await session.start_transaction()

        # Query for a movie that has the title 'Back to the Future'
        query = { "title": "Back to the Future" }
        with sentry_sdk.start_transaction(name="testing_sentry"):
            movie = await movies.find_one(query)

        requests.get("https://www.example.com")

        await session.commit_transaction()

        await client.close()

    except Exception as e:
        raise Exception("Unable to find the document due to the following error: ", e)


async def async_main():
    sentry_sdk.init(
        dsn = DSN,
        debug = True,
        integrations=[PyMongoIntegration()],
        traces_sample_rate=1.0,
    )

    test()

def main():
    asyncio.run(async_main())

if __name__ == '__main__':
    main()
