from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

#Database connection URL for SQLite
DATABASE_URL = "sqlite:///./todosapp.db"

#DATABASE_URL = "postgresql://postgres:123456@localhost/TodoApplicationDatabase"

#DATABASE_URL = "mysql+pymysql://root:Root2613@127.0.0.1:3306/TodoApplicationDatabase"

#SQLAlchemy create Engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

#engine = create_engine(DATABASE_URL)
# You can add more database-related configurations or session management here if needed.

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

#Base class for ORM models
# All models will inherit from this base class
Base = declarative_base()