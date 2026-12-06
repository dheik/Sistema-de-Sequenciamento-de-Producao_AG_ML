import { useState, useEffect, useCallback, useMemo } from 'react';
import { Header } from './components/Header';
import { MatrixGrid } from './components/MatrixGrid';
import { SearchBar } from './components/SearchBar';
import { productionService } from './api';
import type { OrdemProducao } from './api';
import { SequencingPanel } from './components/SequencingPanel';
import { LayoutGrid, Network } from 'lucide-react';

function App() {
  const [, setFases] = useState<string[]>([]);
  const [activeFase] = useState<string>('');
  const [orders, setOrders] = useState<OrdemProducao[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [searchTerm, setSearchTerm] = useState<string>('');
  const [activeView, setActiveView] = useState<'matrix' | 'sequencing'>('matrix');

  const fetchFases = useCallback(async () => {
    try {
      const data = await productionService.getFases();
      setFases(data);
    } catch (error) {
      console.error("Erro ao buscar fases:", error);
    }
  }, []);

  const fetchOrders = useCallback(async (silent = false) => {
    if (!silent) setLoading(true);
    try {
      const data = await productionService.getAllOrdens(activeFase);
      setOrders(data);
    } catch (error) {
      console.error("Erro ao buscar ordens:", error);
    } finally {
      setLoading(false); // Sempre desativa o loading ao final
    }
  }, [activeFase]);

  // Sincronização em tempo real (Polling)
  useEffect(() => {
    const syncAndFetch = async (silent = false) => {
      try {
        await productionService.syncData();
        fetchFases();
        fetchOrders(silent);
        // Notifica o Header que a sincronização ocorreu com sucesso
        window.dispatchEvent(new CustomEvent('sync-status', { detail: { connected: true } }));
      } catch (error) {
        console.error("Erro na sincronização automática:", error);
        // Notifica o Header que houve uma falha de conexão com o backend/planilha
        window.dispatchEvent(new CustomEvent('sync-status', { detail: { connected: false } }));
      }
    };

    // Sincroniza imediatamente mostrando o loading inicial
    syncAndFetch(false);

    // Mantém o painel atualizado a cada 30 segundos silenciosamente
    const intervalId = setInterval(() => syncAndFetch(true), 30000);

    return () => clearInterval(intervalId);
  }, [fetchFases, fetchOrders]);



  // Filtro de busca global em múltiplos campos da ordem
  const filteredOrders = useMemo(() => {
    if (!searchTerm.trim()) return orders;

    const lowerTerm = searchTerm.toLowerCase().trim();
    return orders.filter(o => {
      return (
        (o.ordem && o.ordem.toLowerCase().includes(lowerTerm)) ||
        (o.material && o.material.toLowerCase().includes(lowerTerm)) ||
        (o.texto_breve && o.texto_breve.toLowerCase().includes(lowerTerm)) ||
        (o.status && o.status.toLowerCase().includes(lowerTerm)) ||
        (o.pendencia && o.pendencia.toLowerCase().includes(lowerTerm)) ||
        (o.ct && o.ct.toLowerCase().includes(lowerTerm)) ||
        (o.comentario && o.comentario.toLowerCase().includes(lowerTerm))
      );
    });
  }, [orders, searchTerm]);

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-sans">
      <Header />

      <main className="flex-1 w-full flex flex-col overflow-hidden">
        <div className="w-full px-4 sm:px-6 lg:px-8 mt-4 mb-2 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
          <div className="flex bg-slate-200/50 p-1 rounded-lg">
            <button
              onClick={() => setActiveView('matrix')}
              className={`flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-semibold transition-all ${activeView === 'matrix' ? 'bg-white text-[#0E1C59] shadow-sm' : 'text-slate-500 hover:text-slate-700'}`}
            >
              <LayoutGrid className="w-4 h-4" />
              Matriz de Produção
            </button>
            <button
              onClick={() => setActiveView('sequencing')}
              className={`flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-semibold transition-all ${activeView === 'sequencing' ? 'bg-white text-[#0E1C59] shadow-sm' : 'text-slate-500 hover:text-slate-700'}`}
            >
              <Network className="w-4 h-4" />
              Sequenciamento Inteligente (ML)
            </button>
          </div>
          
          {activeView === 'matrix' && (
            <div className="w-full sm:w-96">
              <SearchBar
                value={searchTerm}
                onChange={setSearchTerm}
                placeholder="Ex: 9366140, Carenagem Movel, Em execução..."
              />
            </div>
          )}
        </div>

        <div className="flex-1 w-full px-4 sm:px-6 lg:px-8 pb-6 overflow-hidden flex flex-col">
          {activeView === 'matrix' ? (
            <MatrixGrid orders={filteredOrders} loading={loading} />
          ) : (
            <div className="flex-1 overflow-auto bg-slate-50 border-t border-slate-200/50 pt-4">
               <SequencingPanel />
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
