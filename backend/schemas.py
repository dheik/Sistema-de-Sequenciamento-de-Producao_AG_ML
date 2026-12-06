from pydantic import BaseModel
from typing import Optional, List

class OrdemProducaoBase(BaseModel):
    ordem: str
    ns_aviao: str
    fase_macro: str
    sub_fase: str
    data_pipo: Optional[str] = ""
    material: Optional[str] = ""
    texto_breve: Optional[str] = ""
    plan_mrp: Optional[str] = ""
    desc_planej: Optional[str] = ""
    status_usuario: Optional[str] = ""
    ct: Optional[str] = ""
    desc_ct: Optional[str] = ""
    pendencia: Optional[str] = ""
    status: Optional[str] = ""
    comentario: Optional[str] = ""

class OrdemProducao(OrdemProducaoBase):
    class Config:
        from_attributes = True

class AviaoBase(BaseModel):
    ns_aviao: str
    fase: str

class SincronizacaoResponse(BaseModel):
    status: str
    mensagem: str

class ParametrosAGRequest(BaseModel):
    tamanho_populacao: int = 50
    max_geracoes: int = 100
    prob_crossover: float = 0.85
    prob_mutacao: float = 0.10
    tamanho_torneio: int = 3
    elitismo: int = 2
    delta_estagnacao: int = 20
    alpha_penalizacao: float = 0.3
    usar_ml: bool = True

class SequenciamentoItemResponse(BaseModel):
    posicao: int
    ns_aviao: str
    risco_atraso: float
    alerta: str

class SequenciamentoResponse(BaseModel):
    sequencia: List[SequenciamentoItemResponse]
    makespan_otimo: float
    makespan_fifo: float
    melhoria_percentual: float
    geracoes_executadas: int
    tempo_execucao_segundos: float
    historico_makespan: List[float]
    avioes_alto_risco: List[str]
    parametros: dict
