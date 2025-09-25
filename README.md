

python3 -m venv venv
source venv/bin/activate

## Setting up pymongo

docker run --rm -p 27017:27017 mongo

http://mongodb.com/docs/languages/python/pymongo-driver/current/get-started/

## Setting up asyncpg

docker run --rm -e POSTGRES_PASSWORD=sentry -p 5432:5432 postgres

Copy our tests!

## Setting up sqlalchemy

https://docs.sqlalchemy.org/en/20/orm/quickstart.html

## Setting up django

django-admin startproject mysite django
python manage.py startapp polls

PYTHONPATH=. python django_sample/manage.py makemigrations polls
PYTHONPATH=. python django_sample/manage.py migrate

PYTHONPATH=. python django_sample/manage.py runserver
