import React, { useState, useEffect } from 'react';
import { Plane } from 'lucide-react';

export const Header: React.FC = () => {
  const [lastUpdate, setLastUpdate] = useState<string>('');
  const [isConnected, setIsConnected] = useState<boolean>(true);

  useEffect(() => {
    const handleSyncStatus = (event: Event) => {
      const customEvent = event as CustomEvent;
      const connected = customEvent.detail?.connected ?? true;
      setIsConnected(connected);

      if (connected) {
        setLastUpdate(new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }));
      }
    };

    setLastUpdate(new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })); // Horário inicial
    window.addEventListener('sync-status', handleSyncStatus);

    return () => window.removeEventListener('sync-status', handleSyncStatus);
  }, []);

  return (
    <header className="w-full h-14 bg-[#0E1C59] shadow-md flex items-center justify-between px-6 shrink-0">
      <div className="flex items-center gap-4">
        {/* Ícone genérico white-label */}
        <div className="h-8 w-8 rounded-md bg-white/15 border border-white/10 flex items-center justify-center">
          <Plane className="h-4 w-4 text-white" />
        </div>

        {/* Divisor vertical sutil adaptado para fundo escuro */}
        <div className="h-6 w-px bg-white/20"></div>

        {/* Títulos do Painel (Textos claros para contraste) */}
        <div className="flex flex-col justify-center">
          <h1 className="text-white font-bold text-xs tracking-wide uppercase leading-tight">
            Painel de Sequenciamento
          </h1>
          <span className="text-white/70 text-[10px] tracking-widest font-semibold uppercase leading-tight">
            PPCP • Linha de Montagem
          </span>
        </div>
      </div>

      {/* Indicador de Status e Atualização */}
      <div className="flex items-center gap-4 text-xs font-medium text-white/80">
        <div className={`flex items-center gap-2 px-3 py-1.5 rounded-md border transition-colors ${isConnected ? 'bg-white/10 border-white/5' : 'bg-red-500/20 border-red-500/50'}`}>
          <div className="relative flex h-2 w-2">
            {isConnected && <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>}
            <span className={`relative inline-flex rounded-full h-2 w-2 ${isConnected ? 'bg-emerald-500' : 'bg-red-500'}`}></span>
          </div>
          <span className={`tracking-wide ${isConnected ? 'text-white' : 'text-red-200'}`}>
            {isConnected ? 'Conectado com Planilha' : 'Conexão Perdida'}
          </span>
        </div>
        <div className="h-4 w-px bg-white/20"></div>
        <span className="tracking-wide">Atualizado: {lastUpdate}</span>
      </div>
    </header>
  );
};
