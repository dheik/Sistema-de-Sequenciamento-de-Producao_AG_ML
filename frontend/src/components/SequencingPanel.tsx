import React, { useState, useEffect } from 'react';
import { Play, Brain, Settings2, ChevronDown, ChevronUp, AlertCircle, CheckCircle2 } from 'lucide-react';
import { sequencingService } from '../services/sequencingService';
import type { SequenciamentoResult, SequenciamentoParams } from '../services/sequencingService';
import { SequenceResultTable } from './SequenceResultTable';
import { ConvergenceChart } from './ConvergenceChart';

export const SequencingPanel: React.FC = () => {
  const [modelTrained, setModelTrained] = useState<boolean>(false);
  const [lastTrainDate, setLastTrainDate] = useState<string>('');
  const [isTraining, setIsTraining] = useState(false);
  const [isRunning, setIsRunning] = useState(false);
  const [showParams, setShowParams] = useState(false);
  const [result, setResult] = useState<SequenciamentoResult | null>(null);
  const [errorMsg, setErrorMsg] = useState('');

  const [params, setParams] = useState<SequenciamentoParams>({
    tamanho_populacao: 50,
    max_geracoes: 100,
    prob_crossover: 0.85,
    prob_mutacao: 0.10,
    usar_ml: true,
    alpha_penalizacao: 0.3
  });

  useEffect(() => {
    checkModelStatus();
    loadLastResult();
  }, []);

  const checkModelStatus = async () => {
    try {
      const status = await sequencingService.getModelStatus();
      if (status.treinado) {
        setModelTrained(true);
        setLastTrainDate(status.data_treino || '');
      } else {
        setModelTrained(false);
      }
    } catch (e) {
      console.error(e);
      setModelTrained(false);
    }
  };

  const loadLastResult = async () => {
    try {
      const res = await sequencingService.getLastResult();
      setResult(res);
    } catch (e) {
      // Ignora erro se não houver resultado
    }
  };

  const handleTrain = async () => {
    setIsTraining(true);
    setErrorMsg('');
    try {
      await sequencingService.trainModel();
      await checkModelStatus();
    } catch (e: any) {
      setErrorMsg(e.response?.data?.detail || 'Erro ao treinar modelo');
    } finally {
      setIsTraining(false);
    }
  };

  const handleRun = async () => {
    setIsRunning(true);
    setErrorMsg('');
    try {
      const res = await sequencingService.runSequencing(params);
      setResult(res);
    } catch (e: any) {
      setErrorMsg(e.response?.data?.detail || 'Erro ao executar sequenciamento');
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div className="flex flex-col gap-6 p-2 max-w-7xl mx-auto w-full pb-10">
      
      {/* Header e Controles */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="p-5 border-b border-slate-100 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h2 className="text-xl font-bold text-slate-800 flex items-center gap-2">
              <Brain className="w-6 h-6 text-[#0E1C59]" />
              Sequenciamento Inteligente — AG + Random Forest
            </h2>
            <p className="text-sm text-slate-500 mt-1">
              Otimize a fila de produção utilizando Algoritmos Genéticos e Machine Learning.
            </p>
          </div>
          
          <div className="flex items-center gap-3">
            {modelTrained ? (
              <div className="flex flex-col items-end">
                <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-700 text-xs font-medium border border-emerald-200">
                  <CheckCircle2 className="w-3.5 h-3.5" /> Modelo Treinado
                </span>
                <span className="text-[10px] text-slate-400 mt-1">Ult. Treino: {lastTrainDate}</span>
              </div>
            ) : (
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-red-50 text-red-700 text-xs font-medium border border-red-200">
                <AlertCircle className="w-3.5 h-3.5" /> Modelo Não Treinado
              </span>
            )}
            
            <button
              onClick={handleTrain}
              disabled={isTraining}
              className="bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 px-4 py-2 rounded-lg text-sm font-medium transition-colors disabled:opacity-50 flex items-center gap-2"
            >
              {isTraining ? <div className="w-4 h-4 border-2 border-slate-400 border-t-transparent rounded-full animate-spin"></div> : <Brain className="w-4 h-4" />}
              {isTraining ? 'Treinando...' : 'Treinar Modelo'}
            </button>
          </div>
        </div>

        {errorMsg && (
          <div className="mx-5 mt-5 p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm">
            {errorMsg}
          </div>
        )}

        <div className="p-5">
          <button 
            onClick={() => setShowParams(!showParams)}
            className="flex items-center gap-2 text-sm font-medium text-slate-600 hover:text-slate-800 transition-colors mb-4"
          >
            <Settings2 className="w-4 h-4" />
            Parâmetros Avançados
            {showParams ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>

          {showParams && (
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 mb-6 p-4 bg-slate-50 rounded-lg border border-slate-100">
              <div>
                <label className="block text-xs font-semibold text-slate-500 uppercase mb-1">Tam. População</label>
                <input type="number" className="w-full p-2 border border-slate-300 rounded-md text-sm" value={params.tamanho_populacao} onChange={e => setParams({...params, tamanho_populacao: parseInt(e.target.value)})} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-500 uppercase mb-1">Max Gerações</label>
                <input type="number" className="w-full p-2 border border-slate-300 rounded-md text-sm" value={params.max_geracoes} onChange={e => setParams({...params, max_geracoes: parseInt(e.target.value)})} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-500 uppercase mb-1">Alpha Penalização</label>
                <input type="number" step="0.1" className="w-full p-2 border border-slate-300 rounded-md text-sm" value={params.alpha_penalizacao} onChange={e => setParams({...params, alpha_penalizacao: parseFloat(e.target.value)})} />
              </div>
              <div className="flex items-center h-full pt-4">
                <label className="flex items-center gap-2 cursor-pointer">
                  <input type="checkbox" className="w-4 h-4 rounded border-slate-300 text-[#0E1C59] focus:ring-[#0E1C59]" checked={params.usar_ml} onChange={e => setParams({...params, usar_ml: e.target.checked})} />
                  <span className="text-sm font-medium text-slate-700">Usar Penalização ML</span>
                </label>
              </div>
            </div>
          )}

          <div className="flex justify-end">
            <button
              onClick={handleRun}
              disabled={isRunning || (!modelTrained && params.usar_ml)}
              className="bg-[#0E1C59] hover:bg-[#152a80] text-white px-6 py-2.5 rounded-lg text-sm font-semibold shadow-sm transition-all flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isRunning ? <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></div> : <Play className="w-4 h-4" />}
              {isRunning ? 'Executando AG...' : 'Executar Sequenciamento'}
            </button>
          </div>
        </div>
      </div>

      {/* Resultados */}
      {result && (
        <div className="flex flex-col gap-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
          
          {/* Cards de Métricas */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-200">
              <p className="text-xs font-semibold text-slate-500 uppercase">Makespan Ótimo (AG)</p>
              <p className="text-2xl font-bold text-[#0E1C59] mt-1">{result.makespan_otimo.toFixed(1)}</p>
            </div>
            <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-200">
              <p className="text-xs font-semibold text-slate-500 uppercase">Makespan Base (FIFO)</p>
              <p className="text-2xl font-bold text-slate-700 mt-1">{result.makespan_fifo.toFixed(1)}</p>
            </div>
            <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-200">
              <p className="text-xs font-semibold text-slate-500 uppercase">Melhoria Percentual</p>
              <p className={`text-2xl font-bold mt-1 ${result.melhoria_percentual > 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                {result.melhoria_percentual > 0 ? '+' : ''}{result.melhoria_percentual.toFixed(2)}%
              </p>
            </div>
            <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-200">
              <p className="text-xs font-semibold text-slate-500 uppercase">Tempo de Execução</p>
              <p className="text-2xl font-bold text-slate-700 mt-1">{result.tempo_execucao_segundos.toFixed(2)}s</p>
            </div>
          </div>

          {/* Gráfico e Tabela */}
          <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
            <div className="bg-white p-5 rounded-xl shadow-sm border border-slate-200">
              <h3 className="text-base font-bold text-slate-800 mb-4">Convergência do AG vs FIFO</h3>
              <ConvergenceChart historico={result.historico_makespan} makespan_fifo={result.makespan_fifo} />
            </div>

            <div className="bg-white p-5 rounded-xl shadow-sm border border-slate-200 flex flex-col max-h-[420px]">
              <h3 className="text-base font-bold text-slate-800 mb-4">Sequência Ótima</h3>
              <div className="flex-1 overflow-auto">
                <SequenceResultTable data={result.sequencia} />
              </div>
            </div>
          </div>
          
        </div>
      )}
    </div>
  );
};
