def calcular_makespan(
    sequencia: list[str],
    tempos_processamento: dict[str, dict[str, float]],
    m_fases: list[str]
) -> float:
    """
    Calcula o makespan C_max para uma permutação de aeronaves.
    
    Parâmetros:
    - sequencia: lista de ns_aviao na ordem de processamento [π1, π2, ..., πn]
    - tempos_processamento: dict no formato {ns_aviao: {fase: tempo_dias}}
    - m_fases: lista ordenada de fases que existem no processo
    
    Implementa a recursão do TCC.
    """
    if not sequencia or not m_fases:
        return 0.0
        
    n = len(sequencia)
    m = len(m_fases)
    
    # Matriz C de tamanho n x m
    # C[i][k] será o tempo de conclusão da i-ésima aeronave na k-ésima fase.
    C = [[0.0 for _ in range(m)] for _ in range(n)]
    
    # Pega o p(i, k)
    def p(aviao_idx, fase_idx):
        aviao = sequencia[aviao_idx]
        fase = m_fases[fase_idx]
        return tempos_processamento.get(aviao, {}).get(fase, 0.0)

    # Base:
    # C[π_1, 1] = p[π_1, 1] (índice 0, 0 no array)
    C[0][0] = p(0, 0)
    
    # C[π_1, k] = C[π_1, k-1] + p[π_1, k]
    for k in range(1, m):
        C[0][k] = C[0][k-1] + p(0, k)
        
    # C[π_i, 1] = C[π_{i-1}, 1] + p[π_i, 1]
    for i in range(1, n):
        C[i][0] = C[i-1][0] + p(i, 0)
        
    # C[π_i, k] = max(C[π_{i-1}, k], C[π_i, k-1]) + p[π_i, k]
    for i in range(1, n):
        for k in range(1, m):
            C[i][k] = max(C[i-1][k], C[i][k-1]) + p(i, k)
            
    # Retorna o makespan total da última aeronave na última fase
    return C[n-1][m-1]

def fitness_base(makespan: float) -> float:
    return 1.0 / makespan if makespan > 0 else 0.0

def fitness_penalizado(
    sequencia: list[str],
    makespan: float,
    riscos: list[float],
    alpha: float = 0.3
) -> float:
    """
    f(π) = 1 / [C_max(π) · Ψ(π, r̂)]
    Ψ(π, r̂) = 1 + α · Σ_{i=1}^{n} i · r̂_{π_i}
    """
    if makespan <= 0:
        return 0.0
        
    psi = 1.0 + alpha * sum(
        (i + 1) * risco
        for i, risco in enumerate(riscos)
    )
    return 1.0 / (makespan * psi)
