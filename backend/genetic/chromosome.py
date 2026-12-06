import random
from dataclasses import dataclass, field

@dataclass
class Cromossomo:
    """
    Representa uma solução completa: permutação ordenada de ns_aviao.
    Ex: ['013', '027', '042', '015'] significa: processar 013 primeiro, depois 027, etc.
    """
    genes: list[str]          # lista de ns_aviao na ordem de sequenciamento
    fitness: float = 0.0
    makespan: float = 0.0
    risco_total: float = 0.0

def crossover_pmx(pai1: Cromossomo, pai2: Cromossomo) -> tuple[Cromossomo, Cromossomo]:
    """
    Implementa o Partially Matched Crossover (PMX).
    Retorna dois novos filhos.
    """
    tamanho = len(pai1.genes)
    if tamanho <= 1:
        return Cromossomo(list(pai1.genes)), Cromossomo(list(pai2.genes))
        
    p1, p2 = sorted(random.sample(range(tamanho), 2))
    
    def criar_filho(p_pai1, p_pai2):
        filho = [None] * tamanho
        
        # Passo 1: Copia o segmento do pai1
        filho[p1:p2+1] = p_pai1[p1:p2+1]
        
        # Mapeamento do segmento: valor_pai1 -> valor_pai2
        # Para PMX precisamos saber para onde redirecionar um elemento de pai2 que já está no segmento do pai1
        # O mapeamento real é: o que está em p_pai2[i] deve ir para a posição onde estava em p_pai2?
        # A forma mais robusta é construir um dict de mapeamento das trocas.
        
        # Passo 2: Para cada elemento no segmento de p_pai2, se ele não está no segmento do p_pai1, precisamos achar onde colocar.
        # PMX mapping: p_pai1[i] -> p_pai2[i]
        mapping = {}
        for i in range(p1, p2+1):
            mapping[p_pai1[i]] = p_pai2[i]
            
        # Preencher o resto com p_pai2, respeitando o mapeamento
        for i in range(tamanho):
            if p1 <= i <= p2:
                continue # já preenchido
            
            elem = p_pai2[i]
            # Aplica o mapeamento transitivo até encontrar um elemento que não está em filho
            while elem in filho[p1:p2+1]:
                elem = mapping[elem]
            
            filho[i] = elem
            
        assert None not in filho
        return filho

    genes_filho1 = criar_filho(pai1.genes, pai2.genes)
    genes_filho2 = criar_filho(pai2.genes, pai1.genes)
    
    filho1 = Cromossomo(genes=genes_filho1)
    filho2 = Cromossomo(genes=genes_filho2)
    
    assert len(set(filho1.genes)) == len(filho1.genes), "PMX gerou duplicata!"
    assert set(filho1.genes) == set(pai1.genes), "PMX perdeu aeronave!"
    
    assert len(set(filho2.genes)) == len(filho2.genes), "PMX gerou duplicata!"
    assert set(filho2.genes) == set(pai2.genes), "PMX perdeu aeronave!"
    
    return filho1, filho2

def mutacao_swap(cromossomo: Cromossomo, prob_mutacao: float) -> Cromossomo:
    """
    Com probabilidade prob_mutacao, seleciona dois índices aleatórios e os troca.
    Retorna novo cromossomo.
    """
    novo_genes = list(cromossomo.genes)
    if random.random() < prob_mutacao and len(novo_genes) >= 2:
        i, j = random.sample(range(len(novo_genes)), 2)
        novo_genes[i], novo_genes[j] = novo_genes[j], novo_genes[i]
        
    return Cromossomo(genes=novo_genes)
