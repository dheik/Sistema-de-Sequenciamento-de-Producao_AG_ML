# Quadros e Legendas das Figuras (Formato ABNT)

> **Instrução:** Copie e cole os quadros abaixo diretamente no seu documento Word para manter a formatação de tabela de texto, conforme exigido pela ABNT. As legendas das figuras em PNG também estão disponíveis aqui.

---

## Legendas das Figuras (Imagens PNG)

**Figura 1 – Fluxograma da arquitetura de dados do Sistema Painel MF**
*(Inserir a imagem figura1_arquitetura.png abaixo desta linha)*
Fonte: O Autor (2024).

**Figura 2 – Ciclo evolutivo do Algoritmo Genético**
*(Inserir a imagem figura2_ciclo_ag.png abaixo desta linha)*
Fonte: O Autor (2024).

**Figura 3 – Interface principal do Painel MF: Matriz de Produção**
*(Inserir a imagem figura3_matriz_producao.png abaixo desta linha)*
Fonte: O Autor (2024).

**Figura 4 – Painel de Sequenciamento Inteligente contendo o Gráfico de Convergência e KPIs**
*(Inserir a imagem figura4_dashboard_convergencia.png abaixo desta linha)*
Fonte: O Autor (2024).

---

## Quadros e Tabelas (Texto Editável)

**Quadro 1 – Comparativo de abordagens para sequenciamento de produção**

| Método de Agendamento | Lógica Principal | Tratamento de Gargalos Dinâmicos | Eficiência em *Makespan* Global |
| :--- | :--- | :--- | :--- |
| **FIFO (*First-In, First-Out*)** | Ordenação cronológica baseada na data de entrada/PIPO. | Nulo. Cego para falhas e quebras de fluxo. | Baixa. Gera tempos ociosos e filas intermitentes. |
| **Regras de Despacho (Heurísticas Simples)** | Escolha baseada no menor tempo de processamento local (SPT, EDD). | Baixo. Tende a encontrar ótimos locais, mas falha no sequenciamento global. | Média. Superior ao FIFO, mas estagna rapidamente. |
| **Algoritmos Genéticos Híbridos (AG + ML)** | Evolução estocástica de sequências inteiras com penalização de risco. | Alto. Isola preventivamente aeronaves com alto risco preditivo de atraso. | Alta. Exploração e convergência global otimizada. |

Fonte: O Autor (2024).

<br>

**Quadro 2 – Parâmetros do Algoritmo Genético utilizados nos experimentos**

| Parâmetro Genético | Valor / Método Configurado | Justificativa Técnica |
| :--- | :--- | :--- |
| **Tamanho da População** | 50 Cromossomos (Sequências) | Balanceamento ótimo entre diversidade genética e custo computacional (memória). |
| **Critério de Parada (Gerações)** | 50 (com parada antecipada após 20 sem melhoria) | Evitar processamento redundante caso ocorra convergência rápida (*Flatline*). |
| **Taxa de Crossover** | 85% | Garantir alta exploração das características genéticas favoráveis (hereditariedade). |
| **Método de Crossover** | PMX (*Partially Matched Crossover*) | Essencial para problemas de permutação, evitando duplicidade de aeronaves (alelos inválidos). |
| **Taxa de Mutação** | 5% | Manter exploração randômica sem destruir o elitismo adquirido nas gerações. |
| **Método de Mutação** | *Swap* (Troca de Posições) | Introduz pequenas perturbações táticas na ordem de sequenciamento. |
| **Método de Seleção** | Torneio (Tamanho $k=3$) | Força a convergência selecionando indivíduos fortes sem eliminar completamente a variabilidade randômica. |

Fonte: O Autor (2024).

<br>

**Quadro 3 – Variáveis preditoras e importâncias do modelo Random Forest**

| Variável (Feature) | Descrição do Dado Extraído do SAP | Importância Relativa Aproximada |
| :--- | :--- | :--- |
| **`delta_t_pipo`** | Diferença entre a data atual e a data prometida original da aeronave (nível de atraso sistêmico inicial). | Alta (~45%) |
| **`historico_falta`** | Quantidade de rubricas MRP com status de restrição material (itens faltantes) associadas ao NS. | Muito Alta (~35%) |
| **`trava_qualidade`** | Sinalizador binário indicando bloqueio por engenharia ou inspeção de qualidade de segurança. | Média (~12%) |
| **`tempo_estacao`** | Tempo médio histórico consumido na estação atual para aquele modelo específico. | Baixa (~8%) |

Fonte: O Autor (2024).
