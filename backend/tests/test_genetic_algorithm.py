import os
import random
import sys
import unittest

# Garante importação dos módulos de backend independentemente do diretório de execução
BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from genetic.chromosome import Cromossomo, crossover_pmx, mutacao_swap
from genetic.fitness import calcular_makespan, fitness_base, fitness_penalizado
from genetic.genetic_algorithm import AlgoritmoGenetico, ParametrosAG


class TestOperadoresGeneticos(unittest.TestCase):
    def test_crossover_pmx_gera_permutacoes_validas(self):
        random.seed(42)
        base = [f"A{i:02d}" for i in range(1, 12)]

        for _ in range(100):
            g1 = list(base)
            g2 = list(base)
            random.shuffle(g1)
            random.shuffle(g2)

            pai1 = Cromossomo(genes=g1)
            pai2 = Cromossomo(genes=g2)

            filho1, filho2 = crossover_pmx(pai1, pai2)

            self.assertEqual(len(filho1.genes), len(base))
            self.assertEqual(len(filho2.genes), len(base))
            self.assertEqual(set(filho1.genes), set(base))
            self.assertEqual(set(filho2.genes), set(base))
            # Pais originais não devem ser modificados
            self.assertEqual(pai1.genes, g1)
            self.assertEqual(pai2.genes, g2)

    def test_crossover_pmx_edge_cases_pequenos(self):
        random.seed(7)
        for tamanho in (0, 1, 2):
            genes = [str(i) for i in range(tamanho)]
            p1 = Cromossomo(genes=list(genes))
            p2 = Cromossomo(genes=list(reversed(genes)))
            f1, f2 = crossover_pmx(p1, p2)
            self.assertEqual(set(f1.genes), set(genes))
            self.assertEqual(set(f2.genes), set(genes))

    def test_mutacao_swap_preserva_permutacao(self):
        random.seed(123)
        original = Cromossomo(genes=["101", "102", "103", "104", "105"])

        sem_mutacao = mutacao_swap(original, prob_mutacao=0.0)
        self.assertEqual(sem_mutacao.genes, original.genes)

        com_mutacao = mutacao_swap(original, prob_mutacao=1.0)
        self.assertEqual(set(com_mutacao.genes), set(original.genes))
        diferencas = sum(a != b for a, b in zip(original.genes, com_mutacao.genes))
        self.assertEqual(diferencas, 2)
        # Cromossomo original permanece intacto
        self.assertEqual(original.genes, ["101", "102", "103", "104", "105"])


class TestFitnessEMakespan(unittest.TestCase):
    def test_calcular_makespan_entradas_vazias(self):
        self.assertEqual(calcular_makespan([], {}, ["F01"]), 0.0)
        self.assertEqual(calcular_makespan(["101"], {"101": {"F01": 3.0}}, []), 0.0)

    def test_calcular_makespan_recursao_flow_shop(self):
        # 2 aeronaves x 2 fases:
        # A1: F1=3, F2=2 -> C(0,0)=3, C(0,1)=5
        # A2: F1=4, F2=1 -> C(1,0)=3+4=7, C(1,1)=max(5, 7)+1=8
        tempos = {
            "A1": {"F1": 3.0, "F2": 2.0},
            "A2": {"F1": 4.0, "F2": 1.0},
        }
        self.assertEqual(calcular_makespan(["A1", "A2"], tempos, ["F1", "F2"]), 8.0)

        # Invertendo para [A2, A1]:
        # A2: C(0,0)=4, C(0,1)=5
        # A1: C(1,0)=7, C(1,1)=max(5, 7)+2=9
        self.assertEqual(calcular_makespan(["A2", "A1"], tempos, ["F1", "F2"]), 9.0)

    def test_fitness_penaliza_risco_no_fim_da_fila(self):
        makespan = 100.0
        riscos_inicio = [0.95, 0.80, 0.20, 0.10]  # Risco alto nas primeiras posições
        riscos_fim = [0.10, 0.20, 0.80, 0.95]     # Risco alto nas últimas posições

        f_inicio = fitness_penalizado(["A", "B", "C", "D"], makespan, riscos_inicio, alpha=0.3)
        f_fim = fitness_penalizado(["D", "C", "B", "A"], makespan, riscos_fim, alpha=0.3)

        self.assertGreater(f_inicio, f_fim)

    def test_fitness_penalizado_alpha_zero_equivale_ao_base(self):
        makespan = 120.0
        riscos = [0.9, 0.4, 0.1]
        self.assertAlmostEqual(
            fitness_penalizado(["A", "B", "C"], makespan, riscos, alpha=0.0),
            fitness_base(makespan),
            places=12,
        )

    def test_fitness_makespan_invalido_retorna_zero(self):
        self.assertEqual(fitness_base(0.0), 0.0)
        self.assertEqual(fitness_penalizado(["A"], 0.0, [0.5], alpha=0.3), 0.0)


class TestAlgoritmoGeneticoIntegrado(unittest.TestCase):
    def test_ag_melhora_ou_iguala_fifo_em_makespan(self):
        avioes = ["101", "102", "103", "104", "105", "106"]
        fases = ["F01", "F02", "F03", "F04"]
        tempos = {
            "101": {"F01": 9.0, "F02": 2.0, "F03": 1.0, "F04": 1.0},
            "102": {"F01": 1.0, "F02": 8.0, "F03": 2.0, "F04": 1.0},
            "103": {"F01": 2.0, "F02": 1.0, "F03": 9.0, "F04": 2.0},
            "104": {"F01": 1.0, "F02": 2.0, "F03": 1.0, "F04": 8.0},
            "105": {"F01": 6.0, "F02": 5.0, "F03": 4.0, "F04": 3.0},
            "106": {"F01": 2.0, "F02": 4.0, "F03": 6.0, "F04": 7.0},
        }
        riscos = {ns: 0.2 for ns in avioes}

        params = ParametrosAG(
            tamanho_populacao=30,
            max_geracoes=40,
            usar_ml=False,
            seed_fifo=True,
            random_seed=42,
        )
        ag = AlgoritmoGenetico(avioes, tempos, riscos, ordem_fifo=avioes, m_fases=fases, params=params)
        resultado = ag.executar()

        self.assertEqual(set(resultado.sequencia_otima), set(avioes))
        self.assertLessEqual(resultado.makespan_otimo, resultado.makespan_fifo)
        self.assertGreaterEqual(resultado.melhoria_percentual, 0.0)

    def test_ag_com_ml_antecipa_aeronaves_de_alto_risco(self):
        # Tempos idênticos => makespan igual para qualquer ordem; apenas risco decide a ordenação
        avioes = ["101", "102", "103", "104", "105"]
        fases = ["F01", "F02"]
        tempos = {ns: {"F01": 3.0, "F02": 3.0} for ns in avioes}
        riscos = {
            "101": 0.05,
            "102": 0.15,
            "103": 0.50,
            "104": 0.85,
            "105": 0.95,
        }

        params = ParametrosAG(
            tamanho_populacao=40,
            max_geracoes=60,
            alpha_penalizacao=0.5,
            usar_ml=True,
            seed_fifo=True,
            random_seed=42,
        )
        ag = AlgoritmoGenetico(avioes, tempos, riscos, ordem_fifo=avioes, m_fases=fases, params=params)
        resultado = ag.executar()

        # As aeronaves de maior risco ("105" e "104") devem aparecer nas duas primeiras posições
        self.assertEqual(resultado.sequencia_otima[:2], ["105", "104"])
        self.assertEqual(set(resultado.sequencia_otima), set(avioes))

    def test_ag_reprodutivel_com_random_seed(self):
        avioes = ["101", "102", "103", "104"]
        fases = ["F01", "F02", "F03"]
        tempos = {
            "101": {"F01": 5.0, "F02": 2.0, "F03": 3.0},
            "102": {"F01": 2.0, "F02": 6.0, "F03": 1.0},
            "103": {"F01": 4.0, "F02": 1.0, "F03": 5.0},
            "104": {"F01": 1.0, "F02": 3.0, "F03": 4.0},
        }
        riscos = {"101": 0.1, "102": 0.8, "103": 0.4, "104": 0.9}

        p1 = ParametrosAG(tamanho_populacao=20, max_geracoes=20, random_seed=99)
        p2 = ParametrosAG(tamanho_populacao=20, max_geracoes=20, random_seed=99)

        r1 = AlgoritmoGenetico(avioes, tempos, riscos, avioes, fases, p1).executar()
        r2 = AlgoritmoGenetico(avioes, tempos, riscos, avioes, fases, p2).executar()

        self.assertEqual(r1.sequencia_otima, r2.sequencia_otima)
        self.assertEqual(r1.makespan_otimo, r2.makespan_otimo)


if __name__ == "__main__":
    unittest.main()
