import time
import random
from dataclasses import dataclass
from .chromosome import Cromossomo, crossover_pmx, mutacao_swap
from .fitness import calcular_makespan, fitness_base, fitness_penalizado

@dataclass
class ParametrosAG:
    tamanho_populacao: int = 50
    max_geracoes: int = 100
    prob_crossover: float = 0.85
    prob_mutacao: float = 0.10
    tamanho_torneio: int = 3
    elitismo: int = 2
    delta_estagnacao: int = 20
    alpha_penalizacao: float = 0.3
    usar_ml: bool = True
    seed_fifo: bool = True
    random_seed: int | None = None

@dataclass
class ResultadoAG:
    sequencia_otima: list[str]
    makespan_otimo: float
    makespan_fifo: float
    melhoria_percentual: float
    historico_makespan: list[float]
    historico_fitness: list[float]
    geracoes_executadas: int
    riscos_por_posicao: list[float]
    avioes_alto_risco: list[str]
    parametros_usados: dict
    tempo_execucao_segundos: float

class AlgoritmoGenetico:
    def __init__(
        self,
        avioes: list[str],
        tempos_processamento: dict[str, dict[str, float]],
        riscos: dict[str, float],
        ordem_fifo: list[str],
        m_fases: list[str],
        params: ParametrosAG
    ):
        self.avioes = avioes
        self.tempos_processamento = tempos_processamento
        self.riscos_dict = riscos  # map: ns_aviao -> risco
        self.ordem_fifo = ordem_fifo
        self.m_fases = m_fases
        self.params = params
        
    def _avaliar_cromossomo(self, cromossomo: Cromossomo):
        makespan = calcular_makespan(cromossomo.genes, self.tempos_processamento, self.m_fases)
        cromossomo.makespan = makespan
        
        riscos_seq = [self.riscos_dict.get(ns, 0.0) for ns in cromossomo.genes]
        cromossomo.risco_total = sum(riscos_seq)
        
        if self.params.usar_ml:
            cromossomo.fitness = fitness_penalizado(
                sequencia=cromossomo.genes,
                makespan=makespan,
                riscos=riscos_seq,
                alpha=self.params.alpha_penalizacao
            )
        else:
            cromossomo.fitness = fitness_base(makespan)

    def _inicializar_populacao(self) -> list[Cromossomo]:
        populacao = []
        n = self.params.tamanho_populacao
        
        if self.params.seed_fifo and self.ordem_fifo and len(self.ordem_fifo) == len(self.avioes):
            populacao.append(Cromossomo(genes=list(self.ordem_fifo)))
            start_idx = 1
        else:
            start_idx = 0
            
        for _ in range(start_idx, n):
            genes = list(self.avioes)
            random.shuffle(genes)
            populacao.append(Cromossomo(genes=genes))
            
        return populacao

    def _torneio(self, populacao: list[Cromossomo]) -> Cromossomo:
        k = self.params.tamanho_torneio
        competidores = random.sample(populacao, k)
        return max(competidores, key=lambda c: c.fitness)

    def executar(self) -> ResultadoAG:
        start_time = time.time()
        if self.params.random_seed is not None:
            random.seed(self.params.random_seed)
        else:
            random.seed()  # Usa a aleatoriedade do sistema
        
        # 1. Inicialização
        populacao = self._inicializar_populacao()
        for c in populacao:
            self._avaliar_cromossomo(c)
            
        # Avalia FIFO para referência (assumindo que o primeiro inserido foi o FIFO se seed_fifo=True)
        # Sendo robusto: calcular explicitamente
        fifo_cromo = Cromossomo(genes=list(self.ordem_fifo))
        self._avaliar_cromossomo(fifo_cromo)
        makespan_fifo = fifo_cromo.makespan
            
        historico_makespan = []
        historico_fitness = []
        
        melhor_global = max(populacao, key=lambda c: c.fitness)
        geracoes_sem_melhora = 0
        geracoes_executadas = 0

        # 2. Ciclo Evolutivo
        for g in range(self.params.max_geracoes):
            geracoes_executadas += 1
            
            # Ordena decrescente por fitness
            populacao.sort(key=lambda c: c.fitness, reverse=True)
            nova_populacao = []
            
            # Elitismo
            elites = populacao[:self.params.elitismo]
            for elite in elites:
                nova_populacao.append(Cromossomo(
                    genes=list(elite.genes),
                    fitness=elite.fitness,
                    makespan=elite.makespan,
                    risco_total=elite.risco_total
                ))
            
            # Preencher resto
            while len(nova_populacao) < self.params.tamanho_populacao:
                pai1 = self._torneio(populacao)
                pai2 = self._torneio(populacao)
                
                if random.random() < self.params.prob_crossover:
                    filho1, filho2 = crossover_pmx(pai1, pai2)
                else:
                    filho1, filho2 = Cromossomo(list(pai1.genes)), Cromossomo(list(pai2.genes))
                    
                filho1 = mutacao_swap(filho1, self.params.prob_mutacao)
                filho2 = mutacao_swap(filho2, self.params.prob_mutacao)
                
                nova_populacao.append(filho1)
                if len(nova_populacao) < self.params.tamanho_populacao:
                    nova_populacao.append(filho2)
                    
            populacao = nova_populacao
            for c in populacao:
                self._avaliar_cromossomo(c)
                
            melhor_da_geracao = max(populacao, key=lambda c: c.fitness)
            historico_makespan.append(melhor_da_geracao.makespan)
            historico_fitness.append(melhor_da_geracao.fitness)
            
            if melhor_da_geracao.fitness > melhor_global.fitness:
                melhor_global = melhor_da_geracao
                geracoes_sem_melhora = 0
            else:
                geracoes_sem_melhora += 1
                
            if geracoes_sem_melhora >= self.params.delta_estagnacao:
                break
                
        end_time = time.time()
        
        melhoria_percentual = 0.0
        if makespan_fifo > 0:
            melhoria_percentual = ((makespan_fifo - melhor_global.makespan) / makespan_fifo) * 100
            
        riscos_seq = [self.riscos_dict.get(ns, 0.0) for ns in melhor_global.genes]
        avioes_alto_risco = [ns for ns, r in zip(melhor_global.genes, riscos_seq) if r > 0.5]
        
        return ResultadoAG(
            sequencia_otima=melhor_global.genes,
            makespan_otimo=melhor_global.makespan,
            makespan_fifo=makespan_fifo,
            melhoria_percentual=melhoria_percentual,
            historico_makespan=historico_makespan,
            historico_fitness=historico_fitness,
            geracoes_executadas=geracoes_executadas,
            riscos_por_posicao=riscos_seq,
            avioes_alto_risco=avioes_alto_risco,
            parametros_usados={
                "tamanho_populacao": self.params.tamanho_populacao,
                "max_geracoes": self.params.max_geracoes,
                "prob_crossover": self.params.prob_crossover,
                "prob_mutacao": self.params.prob_mutacao,
                "tamanho_torneio": self.params.tamanho_torneio,
                "elitismo": self.params.elitismo,
                "usar_ml": self.params.usar_ml,
                "alpha_penalizacao": self.params.alpha_penalizacao
            },
            tempo_execucao_segundos=(end_time - start_time)
        )
