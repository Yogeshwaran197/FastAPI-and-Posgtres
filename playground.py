"""
Python will interact with PostgreSQL directly without any FastAPI routes or endpoints
"""

import os
from dotenv import load_dotenv
load_dotenv()

#step - 1 database_url
 
DATABASE_URL = os.getenv("DATABASE_URL")
print(DATABASE_URL)


#step - 2 (engine)

from sqlalchemy import create_engine, text

engine = create_engine(DATABASE_URL)
with engine.connect() as conn:
    version = conn.execute(text("SELECT version()")).scalar
    print(f"connected to {version}")

