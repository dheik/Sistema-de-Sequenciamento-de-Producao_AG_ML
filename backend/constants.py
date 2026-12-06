import pandas as pd

MAPEAMENTO_FASES = {
    # MONTAGEM ESTRUTURAL
    "F01": {"macro": "MONTAGEM ESTRUTURAL FUSELAGEM", "sub": "Junção Asa / Asa"},
    "F05": {"macro": "JUNÇÃO FINAL", "sub": "Asa-Fuselagem"},

    # EQUIPAGEM E SISTEMAS
    "F02": {"macro": "EQUIPAGEM E SISTEMAS", "sub": "Equipagem de Asa"},
    "F03": {"macro": "EQUIPAGEM E SISTEMAS", "sub": "Pintura de Empenagens"},
    "F04": {"macro": "EQUIPAGEM E SISTEMAS", "sub": "Equipagem de Empenagem"},

    # MONTAGEM FINAL
    "F06": {"macro": "MONTAGEM FINAL", "sub": "Montagem Final 1"},
    "F07": {"macro": "MONTAGEM FINAL", "sub": "Montagem Final 2"},
    "F08": {"macro": "MONTAGEM FINAL", "sub": "Montagem Final 3"},

    # TESTES E FINALIZAÇÃO
    "F09": {"macro": "TESTES E FINALIZAÇÃO", "sub": "Preparação para Voo"},
    "F10": {"macro": "TESTES E FINALIZAÇÃO", "sub": "Pintura Externa"},
    "F11": {"macro": "TESTES E FINALIZAÇÃO", "sub": "Peças Configuráveis"},
}

def classificar_fase(codigo_topo: str) -> tuple:
    """
    Recebe o código de planejamento (ex: PLAN MRP) e retorna a tupla (fase_macro, sub_fase).
    Se o código não for encontrado no dicionário, classifica como ('OUTROS', 'Não Classificado').
    """
    codigo = str(codigo_topo).upper().strip() if pd.notna(codigo_topo) else ""
    
    if codigo in MAPEAMENTO_FASES:
        return (MAPEAMENTO_FASES[codigo]["macro"], MAPEAMENTO_FASES[codigo]["sub"])
        
    return ("OUTROS", "Não Classificado")
