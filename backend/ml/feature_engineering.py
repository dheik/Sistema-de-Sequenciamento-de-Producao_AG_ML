import pandas as pd
from datetime import datetime
from sqlalchemy.orm import Session
import models

FASE_ORDER = [
    "JUNÇÃO ASA / ASA",
    "EQUIPAGEM DE ASA (Sistemas, Cablagens e Comandos)",
    "PINTURA DE EMPENAGENS",
    "EQUIPAGEM DE EMPENAGEM (Vertical e Horizontal)",
    "JUNÇÃO ASA / FUSELAGEM (Integração Estrutural)",
    "MONTAGEM FINAL 1 (Sistemas Elétricos e Power On)",
    "MONTAGEM FINAL 2 (Sistemas Hidráulicos e Cabine)",
    "MONTAGEM FINAL 3 (Motores, Pressurização e Pesagem)",
    "PREPARAÇÃO PARA VOO",
    "PINTURA EXTERNA",
    "PEÇAS CONFIGURÁVEIS",
]

def extrair_features(ns_aviao: str, db_session: Session) -> dict:
    """
    Lê a tabela ordens_producao do SQLite e transforma os dados brutos 
    em um vetor de features numéricas para a aeronave.
    """
    # Buscar todas as ordens para esta aeronave
    ordens = db_session.query(models.OrdemProducaoDB).filter(
        models.OrdemProducaoDB.ns_aviao == ns_aviao
    ).all()

    total_ordens = len(ordens)
    if total_ordens == 0:
        return {}

    x_falta = 0
    x_travada = 0
    x_qualidade = 0
    x_execucao = 0
    x_encerrar = 0
    ordens_com_pendencia = 0
    cts_unicos = set()
    fases_count = {}
    datas_pipo = []

    for ordem in ordens:
        status = (ordem.status or "").upper()
        
        if "FALTA" in status:
            x_falta += 1
        if "TRAVA" in status:
            x_travada += 1
        if "QUALIDADE" in status:
            x_qualidade += 1
        if "EXECU" in status:
            x_execucao += 1
        if "ENCERRAR" in status:
            x_encerrar += 1
            
        pendencia = (ordem.pendencia or "").strip()
        if pendencia and pendencia != "0":
            ordens_com_pendencia += 1
            
        if ordem.ct:
            cts_unicos.add(ordem.ct)
            
        fase = ordem.fase_macro
        if fase:
            fases_count[fase] = fases_count.get(fase, 0) + 1
            
        if ordem.data_pipo:
            datas_pipo.append(ordem.data_pipo)

    prop_pendencia = ordens_com_pendencia / total_ordens
    diversidade_ct = len(cts_unicos)
    
    # fase_ordinal
    fase_mais_frequente = None
    if fases_count:
        fase_mais_frequente = max(fases_count.items(), key=lambda x: x[1])[0]
        
    fase_ordinal = len(FASE_ORDER)
    if fase_mais_frequente in FASE_ORDER:
        fase_ordinal = FASE_ORDER.index(fase_mais_frequente)

    # delta_t_pipo
    delta_t_pipo = 0
    if datas_pipo:
        df_datas = pd.to_datetime(datas_pipo, errors='coerce')
        df_datas = df_datas.dropna()
        if not df_datas.empty:
            min_data = df_datas.min()
            delta_t_pipo = (datetime.today() - min_data).days

    mes_referencia = datetime.today().month
    prop_criticas = (x_falta + x_travada + x_qualidade) / total_ordens

    return {
        "ns_aviao": ns_aviao,
        "x_FALTA": x_falta,
        "x_TRAVADA": x_travada,
        "x_QUALIDADE": x_qualidade,
        "x_EXECUCAO": x_execucao,
        "x_ENCERRAR": x_encerrar,
        "total_ordens": total_ordens,
        "prop_pendencia": prop_pendencia,
        "diversidade_ct": diversidade_ct,
        "fase_ordinal": fase_ordinal,
        "delta_t_pipo": delta_t_pipo,
        "mes_referencia": mes_referencia,
        "prop_criticas": prop_criticas
    }
