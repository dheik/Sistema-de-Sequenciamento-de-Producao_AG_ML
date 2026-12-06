# Sistema Inteligente de Sequenciamento de Produção Baseado em Algoritmos Genéticos e *Machine Learning*

[![Artigo RECIMA21](https://img.shields.io/badge/Artigo-RECIMA21%20v7i11.9527-blue)](https://recima21.com.br/recima21/pt_BR/article/view/9527)
[![DOI](https://img.shields.io/badge/DOI-10.47820%2Frecima21.v7i11.9527-informational)](https://doi.org/10.47820/recima21.v7i11.9527)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-Frontend-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)

Sistema web de apoio à decisão para **Planejamento, Programação e Controle da Produção (PPCP)** aplicado ao sequenciamento de aeronaves em linha de montagem (*Permutation Flow Shop*). O projeto combina **Algoritmos Genéticos (AG)** para minimização do tempo total de produção (*makespan*) com um modelo de **Machine Learning (*Random Forest*)** que estima a probabilidade de atraso de cada aeronave e penaliza sequências que deixam unidades críticas para o final da fila.

---

## Publicação Científica (TCC)

Este repositório acompanha o Trabalho de Conclusão de Curso (TCC) em Engenharia da Computação pela **Universidade de Araraquara (UNIARA)**, publicado na revista científica **RECIMA21 (ISSN 2675-6218)**:

- **Título:** *Sistema Inteligente de Sequenciamento de Produção Baseado em Algoritmos Genéticos e Machine Learning para a Indústria Aeronáutica*
- **Autores:** Diogo Marconato Garcia, Lucas Diniz Dallilo e Fabiana Florian
- **Artigo publicado (RECIMA21):** [Acessar publicação oficial na RECIMA21](https://recima21.com.br/recima21/pt_BR/article/view/9527)
- **DOI:** [https://doi.org/10.47820/recima21.v7i11.9527](https://doi.org/10.47820/recima21.v7i11.9527)
- **PDF completo neste repositório:** [submissao-9527-arquivo-58007.pdf](./submissao-9527-arquivo-58007.pdf)

---

## Visão Geral do Problema e Abordagem

Em linhas de montagem aeronáuticas, a regra tradicional **FIFO (*First-In, First-Out*)** considera apenas a ordem de chegada, ignorando pendências operacionais conhecidas (falta de material, ordens travadas e bloqueios de qualidade).

A arquitetura proposta integra duas técnicas complementares:

1. **Algoritmo Genético (AG):** evolui permutações de aeronaves em um ambiente *Permutation Flow Shop*, utilizando seleção por torneio ($k=3$), *crossover* **PMX (*Partially Matched Crossover*)**, mutação por troca (*swap*), elitismo e critério de parada antecipada por estagnação.
2. **Modelo Preditivo (*Random Forest*):** analisa 12 variáveis operacionais extraídas das ordens de produção e estima o risco de atraso $r_i \in [0, 1]$ de cada aeronave.
3. **Função de Aptidão Híbrida:** incorpora o risco estimado ao cálculo de *makespan* ($C_{\max}$) por meio de um fator de penalidade $\Psi(\pi)$:

$$\text{Fitness}(\pi) = \frac{1}{C_{\max}(\pi) \times \Psi(\pi)}, \quad \text{onde} \quad \Psi(\pi) = 1 + \alpha \cdot \sum_{i=1}^{n} (i \cdot r_i)$$

### Principais Resultados Experimentais

Avaliado em ambiente experimental sobre **351 ordens de produção reais** (342 válidas vinculadas a 11 aeronaves em 8 etapas ativas):

| Indicador | Resultado Experimental |
| :--- | :--- |
| Redução de *makespan* estimado frente ao FIFO | **~37,9%** (de 193 para média de 119,8 unidades de carga em 30 execuções; CV = 2,0%) |
| Redução da exposição ao risco $E(\pi)$ com ML ($\alpha = 0{,}3$ vs. $\alpha = 0$) | **14,3%** ($p < 0{,}001$), sem aumento estatisticamente significativo no *makespan* ($p = 0{,}123$) |
| Antecipação de aeronaves de alto risco na fila | Posição média passa de **5,0** para **2,9** (~2 posições à frente) |
| Tempo médio de resposta (ciclo completo AG + ML) | **~205 ms** (compatível com uso interativo) |

> **Nota metodológica:** conforme detalhado na Seção 3.9 do artigo, os resultados possuem caráter experimental (tempos de etapa aproximados pela contagem de ordens abertas e rótulos de atraso gerados por regras estocásticas do processo), exigindo validação com tempos-padrão e histórico real de atrasos em ambiente industrial.

---

## Arquitetura do Sistema

![Arquitetura geral do sistema](./imagens_tcc/figura1_arquitetura.png)

O sistema está organizado em quatro camadas principais:

- **ETL e Higienização (`backend/sync_data.py`):** leitura da planilha de ordens, padronização de colunas, tratamento de códigos inválidos, mapeamento de fases de montagem e carga no SQLite.
- **Persistência (`data/ppcp.db`):** banco relacional local SQLite via SQLAlchemy.
- **API RESTful + Motor AG/ML (`backend/`):** servidor FastAPI que expõe consultas da matriz produtiva, treinamento do modelo *Random Forest* (`backend/ml/`) e execução do Algoritmo Genético (`backend/genetic/`).
- **Painel Interativo (`frontend/`):** interface em React + TypeScript + Tailwind CSS + Recharts com matriz de produção colorida por criticidade, parametrização do AG, gráfico de convergência e tabela de sequência ótima com alertas de risco.

---

## Stack Tecnológica

### Backend
- **Python 3.10+**, **FastAPI**, **Uvicorn**
- **SQLAlchemy** + **SQLite**
- **Pandas**, **OpenPyXL**, **NumPy**
- **scikit-learn** (*Random Forest*), **joblib**
- **Pydantic**, **python-dotenv**

### Frontend
- **React 19**, **TypeScript**, **Vite**
- **Tailwind CSS**
- **Recharts** (gráficos de convergência e indicadores)
- **Axios**, **Lucide React**

---

## Estrutura do Projeto

```text
.
├── backend/
│   ├── genetic/                  # Cromossomo, fitness, operadores PMX/swap e scheduler
│   ├── ml/                       # Feature engineering, gerador de dataset, treino e preditor
│   │   └── model_artifacts/      # Artefatos gerados em runtime (.pkl, .json, .csv - ignorados no git)
│   ├── routers/                  # Rotas de sequenciamento (/api/sequencing/*)
│   ├── tests/                    # Testes unitários dos operadores e fitness do AG
│   ├── constants.py              # Mapeamentos e regras de classificação de fases
│   ├── database.py               # Configuração SQLAlchemy / SQLite
│   ├── generate_sample_data.py   # Gerador de planilha Excel sintética (white-label)
│   ├── main.py                   # Aplicação FastAPI e rotas principais
│   ├── models.py                 # Modelos ORM
│   ├── schemas.py                # Schemas Pydantic
│   ├── sync_data.py              # Pipeline ETL (Excel -> SQLite)
│   ├── .env.example              # Exemplo de configuração de variáveis de ambiente
│   └── requirements.txt          # Dependências Python
├── frontend/
│   ├── public/                   # Ativos estáticos
│   ├── src/
│   │   ├── components/           # Matriz, painel de sequenciamento, gráfico de convergência, etc.
│   │   ├── services/             # Serviços HTTP (sequenciamento)
│   │   ├── api.ts                # Cliente Axios da API principal
│   │   └── App.tsx               # Componente raiz
│   └── package.json              # Dependências Node.js
├── data/                         # Diretório local para planilha Excel e banco SQLite (não versionados)
├── imagens_tcc/                  # Figuras e diagramas utilizados no artigo
├── submissao-9527-arquivo-58007.pdf  # Artigo / TCC publicado na RECIMA21
├── .gitignore
└── README.md
```

---

## Como Executar Localmente

### Pré-requisitos
- **Python 3.10+**
- **Node.js 18+** e **npm**

### 1. Configurar e iniciar o Backend

```bash
cd backend

# Criar e ativar ambiente virtual
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp .env.example .env

# Gerar planilha sintética de demonstração (data/dados_producao.xlsx)
python generate_sample_data.py

# Executar carga inicial ETL (Excel -> data/ppcp.db)
python sync_data.py

# Iniciar o servidor FastAPI
uvicorn main:app --reload --port 8000
```

> Se preferir utilizar sua própria planilha Excel, coloque-a em `data/` (aba `ORDENS` ou primeira aba, com colunas `ORDEM`, `NS`, `PLAN MRP`, `PIPO`, `STATUS`, `PENDENCIA`, `CT`) e ajuste `EXCEL_PATH` em `backend/.env`.

A documentação interativa da API ficará disponível em `http://localhost:8000/docs`.

### 2. Iniciar o Frontend

Em outro terminal:

```bash
cd frontend
npm install
npm run dev
```

Acesse a aplicação em `http://localhost:5173`.

### 3. Executar os Testes Automatizados

Os testes unitários validam os operadores do Algoritmo Genético (permutações válidas no PMX, mutação *swap*, cálculo recursivo de *makespan*, penalização de risco na função de aptidão e reprodutibilidade por semente):

```bash
# A partir da raiz do repositório
python -m unittest discover -s backend/tests -v
```

---

## Principais Endpoints da API

| Método | Endpoint | Descrição |
| :--- | :--- | :--- |
| `GET` | `/api/fases` | Lista macro fases de produção disponíveis |
| `GET` | `/api/avioes` | Lista aeronaves (NS), com filtro opcional por fase |
| `GET` | `/api/ordens` | Retorna todas as ordens de produção |
| `GET` | `/api/ordens/{ns_aviao}` | Retorna ordens detalhadas de uma aeronave |
| `POST` | `/api/sync` | Aciona manualmente a sincronização ETL (Excel → SQLite) |
| `POST` | `/api/sequencing/train` | Gera dataset e treina o modelo *Random Forest* |
| `GET` | `/api/sequencing/model-status` | Consulta status e métricas do modelo treinado |
| `GET` | `/api/sequencing/feature-importances` | Retorna a importância das variáveis preditoras |
| `POST` | `/api/sequencing/run` | Executa o Algoritmo Genético (com ou sem ML) e retorna a sequência ótima |
| `GET` | `/api/sequencing/last-result` | Retorna o último resultado de sequenciamento em memória |

---

## Nota sobre Dados e Confidencialidade

Por exigência de confidencialidade industrial, a planilha de extração real do SAP (`data/*.xlsx`), o banco de dados populado (`data/*.db`) e os artefatos de modelo gerados localmente (`backend/ml/model_artifacts/*`) **não são versionados** neste repositório público. O sistema pode ser executado com qualquer planilha sintética ou anonimizada que respeite o esquema de colunas esperado em `backend/sync_data.py`.

---

## Como Citar

### ABNT
> GARCIA, Diogo Marconato; DALLILO, Lucas Diniz; FLORIAN, Fabiana. Sistema inteligente de sequenciamento de produção baseado em algoritmos genéticos e machine learning para a indústria aeronáutica. **RECIMA21 - Revista Científica Multidisciplinar**, v. 7, n. 11, e7119527, 2026. DOI: 10.47820/recima21.v7i11.9527. Disponível em: https://recima21.com.br/recima21/pt_BR/article/view/9527.

### BibTeX
```bibtex
@article{garcia2026sequenciamento,
  author  = {Garcia, Diogo Marconato and Dallilo, Lucas Diniz and Florian, Fabiana},
  title   = {Sistema inteligente de sequenciamento de produ{\c{c}}{\~a}o baseado em algoritmos gen{\'e}ticos e machine learning para a ind{\'u}stria aeron{\'a}utica},
  journal = {RECIMA21 - Revista Cient{\'i}fica Multidisciplinar},
  volume  = {7},
  number  = {11},
  pages   = {e7119527},
  year    = {2026},
  doi     = {10.47820/recima21.v7i11.9527},
  url     = {https://recima21.com.br/recima21/pt_BR/article/view/9527}
}
```
