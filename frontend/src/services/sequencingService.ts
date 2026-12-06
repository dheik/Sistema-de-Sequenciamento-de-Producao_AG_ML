import { api } from '../api';

export interface SequenciamentoParams {
  tamanho_populacao?: number;
  max_geracoes?: number;
  prob_crossover?: number;
  prob_mutacao?: number;
  usar_ml?: boolean;
  alpha_penalizacao?: number;
}

export interface SequenciamentoItem {
  posicao: number;
  ns_aviao: string;
  risco_atraso: number;
  alerta: 'CRÍTICO' | 'ATENÇÃO' | 'OK';
}

export interface SequenciamentoResult {
  sequencia: SequenciamentoItem[];
  makespan_otimo: number;
  makespan_fifo: number;
  melhoria_percentual: number;
  geracoes_executadas: number;
  tempo_execucao_segundos: number;
  historico_makespan: number[];
  avioes_alto_risco: string[];
  parametros: Record<string, unknown>;
}

export const sequencingService = {
  runSequencing: async (params?: SequenciamentoParams) => {
    const response = await api.post<SequenciamentoResult>('/sequencing/run', params ?? {});
    return response.data;
  },
  
  trainModel: async () => {
    const response = await api.post('/sequencing/train');
    return response.data;
  },
  
  getModelStatus: async () => {
    const response = await api.get('/sequencing/model-status');
    return response.data;
  },
  
  getFeatureImportances: async () => {
    const response = await api.get<Record<string, number>>('/sequencing/feature-importances');
    return response.data;
  },
  
  getLastResult: async () => {
    const response = await api.get<SequenciamentoResult>('/sequencing/last-result');
    return response.data;
  },
};
