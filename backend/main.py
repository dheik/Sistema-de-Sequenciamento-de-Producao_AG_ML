import os
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import distinct
from typing import List

import models
import schemas
from database import engine, get_db
import sync_data

# Se as tabelas não existirem (ex: no primeiro run sem o banco), o SQLAlchemy pode criá-las.
# Porém, o sync_data.py faz replace através do Pandas. Por segurança, damos create_all.
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Dashboard PPCP API")

from routers.sequencing import router as sequencing_router
app.include_router(sequencing_router)

# Configuração CORS (liberado para o Frontend local)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção restringir para o domínio correto
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/fases", response_model=List[str])
def get_fases(db: Session = Depends(get_db)):
    """Retorna uma lista de strings com as macro fases únicas encontradas no banco."""
    try:
        fases = db.query(models.DimAvioesFasesDB.fase_macro).distinct().all()
        return [f[0] for f in fases if f[0]]
    except Exception as e:
        return []

@app.get("/api/avioes", response_model=List[str])
def get_avioes(fase: str = Query(None, description="Filtro opcional por fase macro"), db: Session = Depends(get_db)):
    """Retorna a lista de aviões (NS) únicos. Pode ser filtrado por fase macro."""
    try:
        query = db.query(models.DimAvioesFasesDB.ns_aviao)
        if fase:
            query = query.filter(models.DimAvioesFasesDB.fase_macro == fase)
        
        avioes = query.distinct().all()
        return [a[0] for a in avioes if a[0]]
    except Exception as e:
        return []

@app.get("/api/ordens/{ns_aviao}", response_model=List[schemas.OrdemProducao])
def get_ordens_por_aviao(ns_aviao: str, db: Session = Depends(get_db)):
    """Retorna as ordens de produção detalhadas para o avião."""
    try:
        ordens = db.query(models.OrdemProducaoDB).filter(models.OrdemProducaoDB.ns_aviao == ns_aviao).all()
        return ordens
    except Exception as e:
        return []

@app.get("/api/ordens", response_model=List[schemas.OrdemProducao])
def get_todas_ordens(fase: str = Query(None, description="Filtro opcional por fase macro"), db: Session = Depends(get_db)):
    """Retorna todas as ordens de produção, opcionalmente filtradas por fase macro."""
    try:
        query = db.query(models.OrdemProducaoDB)
        if fase:
            query = query.filter(models.OrdemProducaoDB.fase_macro == fase)
        return query.all()
    except Exception as e:
        return []

@app.post("/api/sync", response_model=schemas.SincronizacaoResponse)
def sync_data_endpoint(background_tasks: BackgroundTasks):
    """Rota para acionar manualmente a sincronização ETL (SQLite)."""
    # Se quiser esperar, pode chamar síncrono. Como o arquivo pode ser grande,
    # ou se for rápido, chamamos síncrono para garantir o status no momento para o frontend.
    # Dado que é Excel, pode levar alguns segundos. 
    try:
        sync_data.run_etl()
        return schemas.SincronizacaoResponse(status="success", mensagem="Sincronização concluída com sucesso.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
