import os
import urllib.parse
from sqlalchemy.engine.url import URL

db_user = "adminadmin"
db_password = "&@Mh[[3nQowN1MOf"  
db_host = "konsultacjedb.postgres.database.azure.com"
db_name = "postgres"

connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=db_user,
    password=db_password,
    host=db_host,
    port=5432,
    database=db_name,
    query={"sslmode": "require"},
)

class Config:
    SECRET_KEY = 'mysecretkey'
    SQLALCHEMY_DATABASE_URI = connection_url
    #SQLALCHEMY_DATABASE_URI = "sqlite:///database.db"
   