from sqlalchemy.orm import Session
from fastapi import HTTPException
import models
from ml.feature_engineering import extrair_features
from ml.predictor import AtrasoPredictor
from genetic.genetic_algorithm import AlgoritmoGenetico, ParametrosAG, ResultadoAG

def executar_sequenciamento(
    db_session: Session,
    params: ParametrosAG | None = None
) -> ResultadoAG:
    if params is None:
        params = ParametrosAG()
        
    # 1. Buscar aeronaves únicas que tenham ordens com status != 'ENCERRAR' (ou equivalente)
    # Primeiro buscamos todas as ordens abertas
    ordens_abertas = db_session.query(models.OrdemProducaoDB).filter(
        models.OrdemProducaoDB.status.notilike('%ENCERRAR%')
    ).all()
    
    avioes_elegiveis = list(set(o.ns_aviao for o in ordens_abertas if o.ns_aviao and o.ns_aviao != 'S/ NS'))
    
    if not avioes_elegiveis:
        raise HTTPException(status_code=422, detail="Nenhuma aeronave com ordens pendentes encontrada no banco de dados.")
        
    # 2 e 3. Extrair features e calcular tempos_processamento
    tempos_processamento = {}
    features_list = []
    ns_para_feature_idx = {}
    
    for i, ns in enumerate(avioes_elegiveis):
        feats = extrair_features(ns, db_session)
        features_list.append(feats)
        ns_para_feature_idx[ns] = i
        
        # Tempos de processamento
        ordens_aviao = [o for o in ordens_abertas if o.ns_aviao == ns]
        tempos = {}
        for o in ordens_aviao:
            fase = o.sub_fase
            if fase:
                tempos[fase] = tempos.get(fase, 0) + 1
        tempos_processamento[ns] = tempos
        
    # Extrair fases dinâmicas para o Makespan
    m_fases = sorted(list(set(o.sub_fase for o in ordens_abertas if o.sub_fase)))
        
    # 4. Predictor ML
    riscos_dict = {ns: 0.0 for ns in avioes_elegiveis}
    if params.usar_ml:
        try:
            predictor = AtrasoPredictor()
            riscos = predictor.predict_risco_batch(features_list)
            for ns, risco in zip(avioes_elegiveis, riscos):
                riscos_dict[ns] = risco
        except FileNotFoundError as e:
            # Se pediu ML mas não tem modelo treinado, fall-back ou throw.
            # O ideal é throw para o frontend tratar
            raise HTTPException(status_code=400, detail=str(e))
            
    # 5. Calcular FIFO (ordenar por delta_t_pipo descrescente - mais vencido primeiro)
    avioes_fifo = sorted(
        avioes_elegiveis,
        key=lambda ns: features_list[ns_para_feature_idx[ns]].get('delta_t_pipo', 0),
        reverse=True
    )
    
    # 6. Instanciar e executar
    ag = AlgoritmoGenetico(
        avioes=avioes_elegiveis,
        tempos_processamento=tempos_processamento,
        riscos=riscos_dict,
        ordem_fifo=avioes_fifo,
        m_fases=m_fases,
        params=params
    )
    
    return ag.executar()
