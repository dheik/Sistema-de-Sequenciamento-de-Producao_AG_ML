import os
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from schemas import ParametrosAGRequest, SequenciamentoResponse, SequenciamentoItemResponse
from genetic.scheduler import executar_sequenciamento
from genetic.genetic_algorithm import ParametrosAG
from ml.dataset_generator import gerar_dataset
from ml.train_model import treinar

router = APIRouter(prefix="/api/sequencing", tags=["sequencing"])

_ultimo_resultado = None

@router.post("/run", response_model=SequenciamentoResponse)
def run_sequencing(params: ParametrosAGRequest = None, db: Session = Depends(get_db)):
    global _ultimo_resultado
    
    ag_params = ParametrosAG()
    if params:
        ag_params.tamanho_populacao = params.tamanho_populacao
        ag_params.max_geracoes = params.max_geracoes
        ag_params.prob_crossover = params.prob_crossover
        ag_params.prob_mutacao = params.prob_mutacao
        ag_params.tamanho_torneio = params.tamanho_torneio
        ag_params.elitismo = params.elitismo
        ag_params.delta_estagnacao = params.delta_estagnacao
        ag_params.alpha_penalizacao = params.alpha_penalizacao
        ag_params.usar_ml = params.usar_ml

    try:
        resultado_ag = executar_sequenciamento(db, ag_params)
        
        # Mapear ResultadoAG para SequenciamentoResponse
        sequencia_response = []
        for i, (ns, risco) in enumerate(zip(resultado_ag.sequencia_otima, resultado_ag.riscos_por_posicao)):
            alerta = "OK"
            if risco > 0.7:
                alerta = "CRÍTICO"
            elif risco > 0.5:
                alerta = "ATENÇÃO"
                
            sequencia_response.append(SequenciamentoItemResponse(
                posicao=i+1,
                ns_aviao=ns,
                risco_atraso=risco,
                alerta=alerta
            ))
            
        resp = SequenciamentoResponse(
            sequencia=sequencia_response,
            makespan_otimo=resultado_ag.makespan_otimo,
            makespan_fifo=resultado_ag.makespan_fifo,
            melhoria_percentual=resultado_ag.melhoria_percentual,
            geracoes_executadas=resultado_ag.geracoes_executadas,
            tempo_execucao_segundos=resultado_ag.tempo_execucao_segundos,
            historico_makespan=resultado_ag.historico_makespan,
            avioes_alto_risco=resultado_ag.avioes_alto_risco,
            parametros=resultado_ag.parametros_usados
        )
        
        _ultimo_resultado = resp
        return resp
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/model-status")
def get_model_status():
    meta_path = "ml/model_artifacts/model_metadata.json"
    if not os.path.exists(meta_path):
        return {"treinado": False, "mensagem": "Modelo não treinado. Execute POST /api/sequencing/train primeiro."}
    
    with open(meta_path, 'r') as f:
        return json.load(f)

@router.post("/train")
def train_model(db: Session = Depends(get_db)):
    try:
        # Gera dataset com n amostras sintéticas por avião atual (usa 30 como no default)
        gerar_dataset(db, n_samples_por_aviao=30)
        # Treina e salva modelo
        metadata = treinar()
        return metadata
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/feature-importances")
def get_feature_importances():
    path = "ml/model_artifacts/feature_importances.json"
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Importâncias não encontradas.")
    with open(path, 'r') as f:
        return json.load(f)

@router.get("/last-result", response_model=SequenciamentoResponse)
def get_last_result():
    if _ultimo_resultado is None:
        raise HTTPException(status_code=404, detail="Nenhum resultado anterior encontrado em memória.")
    return _ultimo_resultado
