# database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from urllib.parse import quote_plus
from dotenv import load_dotenv
import os

load_dotenv()

password = quote_plus(os.getenv("DATABASE_PASSWORD"))
user     = os.getenv("DATABASE_USER")     
host     = os.getenv("DATABASE_HOST")     
name     = os.getenv("DATABASE_NAME")

DATABASE_URL = f"mysql+pymysql://{user}:{password}@{host}:3306/{name}"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Dependency — gives each request a DB session then closes it
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()