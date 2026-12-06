# Frontend — Painel de Sequenciamento PPCP

Interface web em **React + TypeScript + Vite** para visualização da matriz de produção por fase/aeronave e operação do motor híbrido de sequenciamento (**Algoritmo Genético + Machine Learning**).

## Stack

- **React 19** + **TypeScript**
- **Vite** (bundler e dev server)
- **Tailwind CSS** (estilização)
- **Recharts** (gráfico de convergência do AG vs. FIFO)
- **Axios** (comunicação com a API FastAPI)
- **Lucide React** (ícones)

## Principais Componentes

| Componente | Responsabilidade |
| :--- | :--- |
| `Header.tsx` | Cabeçalho do painel, status de conexão com a API e horário da última sincronização |
| `MatrixGrid.tsx` | Matriz de produção (fases × aeronaves) com sinalização visual por criticidade |
| `OrderModal.tsx` | Detalhamento das ordens de produção de uma célula selecionada |
| `OrdersTable.tsx` | Visualização tabular filtrável das ordens |
| `SequencingPanel.tsx` | Parametrização do AG (população, gerações, taxa de crossover/mutação, peso $\alpha$ do ML) e acionamento do treino/execução |
| `ConvergenceChart.tsx` | Curva de convergência do *makespan* ao longo das gerações comparada ao FIFO |
| `SequenceResultTable.tsx` | Fila ótima sugerida com risco estimado e alertas (`OK`, `ATENÇÃO`, `CRÍTICO`) |

## Como Executar

Certifique-se de que o backend FastAPI está rodando em `http://localhost:8000` (configurado em `src/api.ts`).

```bash
# Instalar dependências
npm install

# Rodar em modo desenvolvimento (http://localhost:5173)
npm run dev

# Verificar lint
npm run lint

# Gerar build de produção (inclui checagem TypeScript via tsc -b)
npm run build
```
