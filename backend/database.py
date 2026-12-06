import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DB_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "ppcp.db")

# Garante que a pasta data exista antes de criar o engine
os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)

# Normaliza o caminho para o formato URI do SQLite
db_path = os.path.abspath(DB_FILE).replace('\\', '/')
SQLALCHEMY_DATABASE_URL = f"sqlite:///{db_path}"

# Configuração do Engine e Sessão
# check_same_thread=False é necessário no SQLite para o FastAPI
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Dependência para as rotas da API
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
