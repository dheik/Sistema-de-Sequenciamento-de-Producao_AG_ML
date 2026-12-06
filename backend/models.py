from sqlalchemy import Column, String
from database import Base

class OrdemProducaoDB(Base):
    __tablename__ = "ordens_producao"
    
    ordem = Column(String, primary_key=True, index=True)
    ns_aviao = Column(String, index=True)
    fase_macro = Column(String, index=True)
    sub_fase = Column(String, index=True)
    data_pipo = Column(String)
    material = Column(String)
    texto_breve = Column(String)
    plan_mrp = Column(String)
    desc_planej = Column(String)
    status_usuario = Column(String)
    ct = Column(String)
    desc_ct = Column(String)
    pendencia = Column(String)
    status = Column(String)
    comentario = Column(String)

class DimAvioesFasesDB(Base):
    __tablename__ = "dim_avioes_fases"
    
    ns_aviao = Column(String, primary_key=True)
    fase_macro = Column(String, primary_key=True)
