import os

from dotenv import load_dotenv
from sqlalchemy.orm import declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

load_dotenv()

db_url = os.getenv("DB_URL")
if not db_url:
  raise ValueError("DB_URL is not set")

engine = create_async_engine(db_url)
SessionLocal = async_sessionmaker(autoflush=False, bind=engine)

Base = declarative_base()


async def getDB():
    async with SessionLocal() as session:
        yield session
