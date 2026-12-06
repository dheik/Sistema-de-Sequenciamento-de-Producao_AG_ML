import os
import random
import numpy as np
import pandas as pd
from sqlalchemy.orm import Session
import models
from .feature_engineering import extrair_features

def calcular_risco_base(features: dict, variar_coeficientes: bool = True) -> float:
    """
    Retorna uma probabilidade de atraso [0, 1] baseada em regras de domínio aeronáutico.
    Baseado em: Aramesh et al. (2022) e Wang et al. (2024).
    
    LIMITAÇÃO DA PROVA DE CONCEITO (CIRCULARIDADE):
    O modelo de Machine Learning treinado sobre estas labels corre o risco de 
    aprender a "fórmula" descrita abaixo, em vez de aprender a prever o atraso real.
    Em um ambiente de produção (SAP), esta função determinística será substituída 
    por 'Rotulagem Retrospectiva' (mineração de atrasos históricos, datas PIPO 
    ultrapassadas de fato e ordens efetivamente travadas).
    """
    risco = 0.0

    # Variabilidade dos coeficientes para demonstrar robustez do modelo,
    # reduzindo o aprendizado de uma regra estrita e fixa (quebrando a circularidade perfeita)
    peso_falta = 0.15 * np.random.uniform(0.8, 1.2) if variar_coeficientes else 0.15
    peso_travada = 0.12 * np.random.uniform(0.8, 1.2) if variar_coeficientes else 0.12
    peso_pend = 0.20 * np.random.uniform(0.8, 1.2) if variar_coeficientes else 0.20
    peso_crit = 0.25 * np.random.uniform(0.8, 1.2) if variar_coeficientes else 0.25

    # Regra 1: Ordens FALTA são o principal indicador de atraso
    risco += min(features['x_FALTA'] * peso_falta, 0.45)

    # Regra 2: Ordens TRAVADA bloqueiam toda a sequência
    risco += min(features['x_TRAVADA'] * peso_travada, 0.30)

    # Regra 3: Alta proporção de pendências
    risco += features['prop_pendencia'] * peso_pend

    # Regra 4: Alta proporção de ordens críticas
    risco += features['prop_criticas'] * peso_crit

    # Regra 5: Aeronave em fase inicial tem mais risco (fases 0-2)
    if features['fase_ordinal'] <= 2:
        risco += 0.10 * (np.random.uniform(0.8, 1.2) if variar_coeficientes else 1.0)

    # Regra 6: PIPO muito vencido
    if features['delta_t_pipo'] > 30:
        risco += 0.15
    elif features['delta_t_pipo'] > 14:
        risco += 0.07

    # Regra 7: Sazonalidade — meses de férias/recesso reduzem capacity
    if features['mes_referencia'] in [1, 7, 12]:
        risco += 0.05

    return min(max(risco, 0.0), 1.0)

def minerar_rotulo_retrospectivo_sap(features: dict, db_session: Session = None) -> int:
    """
    Simula a extração de dados históricos reais do SAP (Rotulagem Retrospectiva).
    Em vez de gerar Y por uma fórmula sintética, busca se a aeronave TEVE material
    em falta ou datas PIPO ultrapassadas no passado real.
    
    Atualmente retorna fallback para a prova de conceito (regra com ruído binomial),
    mas documenta a arquitetura de transição para o modelo de produção.
    """
    # Exemplo de lógica real de mineração no SAP (pseudo-código):
    # atrasos_historicos = db_session.query(SAP_Historico).filter(...).count()
    # return 1 if atrasos_historicos > 0 else 0
    
    # Como não temos as tabelas históricas do SAP na PoC, utilizamos 
    # o cálculo determinístico como proxy, mas adicionando estocasticidade.
    return None

def gerar_dataset(db_session: Session, n_samples_por_aviao: int = 200) -> pd.DataFrame:
    # Buscar todas as aeronaves únicas
    avioes = db_session.query(models.DimAvioesFasesDB.ns_aviao).distinct().all()
    ns_avioes = [a[0] for a in avioes if a[0]]
    
    dados = []
    
    colunas_numericas = [
        'x_FALTA', 'x_TRAVADA', 'x_QUALIDADE', 'x_EXECUCAO', 'x_ENCERRAR',
        'total_ordens', 'prop_pendencia', 'diversidade_ct', 'fase_ordinal',
        'delta_t_pipo', 'mes_referencia', 'prop_criticas'
    ]
    
    for ns in ns_avioes:
        features_base = extrair_features(ns, db_session)
        if not features_base:
            continue
            
        for _ in range(n_samples_por_aviao):
            # Perturbar levemente as features numéricas
            features_pertubadas = {}
            for col in colunas_numericas:
                val = features_base[col]
                # Aumentando o ruído gaussiano (std = 30% do valor base) para evitar overfitting absoluto
                ruido = np.random.normal(0, max(0.5, abs(val) * 0.3))
                novo_val = max(0, val + ruido) # Não permite valores negativos
                
                # Se a coluna original era inteira, arredondar (opcional, mas ajuda a manter coerência)
                if isinstance(val, int) and col not in ['fase_ordinal', 'mes_referencia']:
                    novo_val = round(novo_val)
                elif col in ['fase_ordinal', 'mes_referencia']:
                    novo_val = val # não alterar índices categoricos ordinais
                
                features_pertubadas[col] = novo_val
            
            risco_base = calcular_risco_base(features_pertubadas)
            
            # Tenta utilizar rotulagem retrospectiva (se ativado e implementado)
            # label_real = minerar_rotulo_retrospectivo_sap(features_pertubadas, db_session)
            label_real = None
            
            if label_real is not None:
                label = label_real
            else:
                # Utilizar um sorteio binomial (flip the coin) onde a chance de dar 1 (atrasado) é igual ao risco base.
                # Isso impede que a rede neural crie regras 100% perfeitas (overfitting) e a força a retornar as probabilidades!
                # Variação nos coeficientes garante robustez contra a circularidade extrema da fórmula.
                label = np.random.binomial(1, risco_base)
            
            linha = features_pertubadas.copy()
            linha['atrasado'] = label
            dados.append(linha)
            
    df = pd.DataFrame(dados)
    
    # Salvar
    os.makedirs('ml/model_artifacts', exist_ok=True)
    df.to_csv('ml/model_artifacts/dataset_treino.csv', index=False)
    
    return df
