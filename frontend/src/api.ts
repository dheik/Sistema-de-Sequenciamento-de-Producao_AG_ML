import axios from 'axios';

export const api = axios.create({
  baseURL: 'http://localhost:8000/api', // Endereço padrão do Uvicorn
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface OrdemProducao {
  ordem: string;
  ns_aviao: string;
  fase_macro: string;
  sub_fase: string;
  data_pipo?: string;
  material: string;
  texto_breve: string;
  plan_mrp: string;
  desc_planej: string;
  status_usuario: string;
  ct: string;
  desc_ct: string;
  pendencia: string;
  status: string;
  comentario: string;
}

export const productionService = {
  getFases: async () => {
    const response = await api.get<string[]>('/fases');
    return response.data;
  },
  
  getAvioes: async (fase?: string) => {
    const url = fase ? `/avioes?fase=${encodeURIComponent(fase)}` : '/avioes';
    const response = await api.get<string[]>(url);
    return response.data;
  },
  
  getAllOrdens: async (fase?: string): Promise<OrdemProducao[]> => {
    const url = fase ? `/ordens?fase=${encodeURIComponent(fase)}` : '/ordens';
    const response = await api.get(url);
    return response.data;
  },

  getOrdensPorAviao: async (ns_aviao: string): Promise<OrdemProducao[]> => {
    const response = await api.get<OrdemProducao[]>(`/ordens/${encodeURIComponent(ns_aviao)}`);
    return response.data;
  },
  
  syncData: async () => {
    const response = await api.post('/sync');
    return response.data;
  }
};
