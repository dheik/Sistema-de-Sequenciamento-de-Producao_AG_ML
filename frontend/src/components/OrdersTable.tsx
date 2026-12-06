import React from 'react';
import type { OrdemProducao } from '../api';

interface OrdersTableProps {
  orders: OrdemProducao[];
}

export const OrdersTable: React.FC<OrdersTableProps> = ({ orders }) => {
  if (!orders || orders.length === 0) {
    return <div className="p-4 text-sm text-slate-500 text-center">Nenhuma ordem encontrada.</div>;
  }

  const getPendenciaBadge = (pendencia: string) => {
    if (!pendencia || pendencia.trim() === '' || pendencia === '0') {
      return <span className="text-slate-400">-</span>;
    }
    return (
      <span className="bg-red-100 text-red-700 px-2 py-1 rounded text-xs font-bold inline-block max-w-[150px] truncate" title={pendencia}>
        {pendencia}
      </span>
    );
  };

  const getStatusBadge = (statusText: string | undefined) => {
    if (!statusText || statusText.trim() === "") {
      return <span className="bg-slate-50 text-slate-400 border border-slate-200 px-2 py-1 rounded text-[11px] font-semibold">-</span>;
    }
    let key = statusText.toUpperCase().trim();
    if (key.includes("EXECU")) key = "EM EXECUÇÃO";
    
    // Dicionário de Status mapeado para os Níveis solicitados
    const STATUS_COLORS: Record<string, string> = {
      // NÍVEL 1: CRÍTICOS
      "FALTA": "bg-red-50 text-red-800 border-red-500",
      "TRAVADA": "bg-red-50 text-red-800 border-red-500",
      "QUALIDADE": "bg-red-50 text-red-800 border-red-500",
      "PANE ROTEIRO": "bg-red-50 text-red-800 border-red-500",
      "FORNECER": "bg-red-50 text-red-800 border-red-500",
      
      // NÍVEL 2: ATENÇÃO
      "AG. PAGAMENTO": "bg-amber-50 text-amber-800 border-amber-400",
      "AG. RODADA DE LINHA": "bg-amber-50 text-amber-800 border-amber-400",
      "EXTERNA": "bg-amber-50 text-amber-800 border-amber-400",
      "ANALISAR": "bg-amber-50 text-amber-800 border-amber-400",
      "ENCERRAR": "bg-amber-50 text-amber-800 border-amber-400",

      // NÍVEL 3: AÇÃO NECESSÁRIA
      "LIBERAR": "bg-blue-50 text-blue-800 border-blue-400",
      "EXECUTAR": "bg-blue-50 text-blue-800 border-blue-400",
      "FLEGAR": "bg-blue-50 text-blue-800 border-blue-400",

      // NÍVEL 4: FLUINDO
      "EM EXECUÇÃO": "bg-emerald-50 text-emerald-800 border-emerald-400",

      // NÍVEL 5: NÃO MAPEADO
      "DEFAULT": "bg-slate-50 text-slate-600 border-slate-300"
    };

    const corClass = STATUS_COLORS[key] || STATUS_COLORS["DEFAULT"];
    
    // Nível 1: ponto piscante
    const isCritical = ["FALTA", "TRAVADA", "QUALIDADE", "PANE ROTEIRO", "FORNECER"].includes(key);
    
    return (
      <span className={`border px-2 py-1 rounded text-[10px] font-bold uppercase tracking-wider inline-flex items-center gap-1.5 ${corClass}`}>
        {isCritical && <span className="w-1.5 h-1.5 rounded-full bg-red-500 animate-pulse shadow-[0_0_4px_rgba(239,68,68,0.8)]"></span>}
        {statusText.trim()}
      </span>
    );
  };

  return (
    <div className="overflow-x-auto w-full max-h-[500px]">
      <table className="w-full text-left text-sm whitespace-nowrap">
        <thead className="bg-white text-slate-500 sticky top-0 z-10 text-xs uppercase tracking-wider border-b border-slate-200 shadow-sm">
          <tr>
            <th className="px-4 py-3 font-medium">Ordem</th>
            <th className="px-4 py-3 font-medium">Material</th>
            <th className="px-4 py-3 font-medium">Texto Breve</th>
            <th className="px-4 py-3 font-medium">Plan.</th>
            <th className="px-4 py-3 font-medium text-center">CT</th>
            <th className="px-4 py-3 font-medium">Desc. CT</th>
            <th className="px-4 py-3 font-medium">Pendência</th>
            <th className="px-4 py-3 font-medium">Status</th>
            <th className="px-4 py-3 font-medium w-full">Comentário</th>
          </tr>
        </thead>
        <tbody className="bg-white">
          {orders.map((ordem, idx) => {
            const isZeroPendencia = !ordem.pendencia || ordem.pendencia.trim() === '' || ordem.pendencia === '0';
            const isLib = ordem.status?.toUpperCase().includes('ENCERRAR') || ordem.status?.toUpperCase().includes('EXECU');
            const rowIsMuted = isZeroPendencia && isLib;
            
            return (
              <tr 
                key={ordem.ordem + idx} 
                className={`border-b border-slate-100 hover:bg-slate-50 transition-colors ${rowIsMuted ? 'opacity-70 hover:opacity-100' : 'opacity-100'}`}
              >
                <td className="px-4 py-3 font-mono text-slate-800 font-medium">{ordem.ordem}</td>
                <td className="px-4 py-3 text-slate-600">{ordem.material}</td>
                <td className="px-4 py-3 max-w-xs truncate font-medium text-slate-800" title={ordem.texto_breve}>
                  {ordem.texto_breve}
                </td>
                <td className="px-4 py-3 text-xs text-slate-500 font-bold" title={ordem.desc_planej}>
                  {ordem.plan_mrp}
                </td>
                <td className="px-4 py-3 text-slate-700 text-center">
                  <div className="flex flex-col items-center">
                    <span className="font-bold bg-slate-100 px-2 py-0.5 rounded text-xs">{ordem.ct}</span>
                  </div>
                </td>
                <td className="px-4 py-3 text-xs text-slate-600 whitespace-normal min-w-[200px]" title={ordem.desc_ct}>
                  {ordem.desc_ct || '-'}
                </td>
                <td className="px-4 py-3">
                  {getPendenciaBadge(ordem.pendencia)}
                </td>
                <td className="px-4 py-3">
                  {getStatusBadge(ordem.status)}
                </td>
                <td className="px-4 py-3 text-slate-500 italic whitespace-normal min-w-[250px] text-[11px] leading-relaxed">
                  {ordem.comentario || <span className="text-slate-300 not-italic">-</span>}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
};
