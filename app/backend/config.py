import os
import urllib.parse
from sqlalchemy.engine.url import URL

db_user = "adminadmin"
db_password = "&@Mh[[3nQowN1MOf"  # Keep it exactly as it is
db_host = "konsultacjedb.postgres.database.azure.com"
db_name = "postgres"

# 2. Build the URL object (This handles the special characters automatically)
connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=db_user,
    password=db_password,
    host=db_host,
    port=5432,
    database=db_name,
    query={"sslmode": "require"},
)

# url = 'postgresql://adminadmin:&@Mh[[3nQowN1MOf@konsultacjedb.postgres.database.azure.com:5432/postgres?sslmode=require'
class Config:
    SECRET_KEY = 'mysecretkey'
    SQLALCHEMY_DATABASE_URI = connection_url
    # SQLALCHEMY_TRACK_MODIFICATIONS = False