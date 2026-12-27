import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker, DeclarativeBase

load_dotenv()

# Зададим параметры подключения к БД
database_url = URL.create(
    drivername="postgresql+psycopg",
    username=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    host=os.environ["DB_HOST"],
    port=int(os.environ["DB_PORT"]),
    database=os.environ["POSTGRES_DB"]
)

# Создадим подключение к БД
engine = create_engine(database_url, pool_pre_ping=True)

# Создадим фабрику сессий
SessionLocal=sessionmaker(bind=engine)

# Создадим базовый класс для таблиц
class Base(DeclarativeBase):
    pass


# Получим сессию для работы с БД
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()