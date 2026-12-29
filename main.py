from playground import DATABASE_URL
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, Text, String, Column , Integer
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("Invalid Database url")

print(DATABASE_URL)

