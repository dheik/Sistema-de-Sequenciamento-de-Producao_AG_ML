import React from 'react';
import type { SequenciamentoItem } from '../services/sequencingService';

interface Props {
  data: SequenciamentoItem[];
}

export const SequenceResultTable: React.FC<Props> = ({ data }) => {
  if (!data || data.length === 0) {
    return <div className="text-slate-500 text-sm italic py-4">Nenhum dado para exibir.</div>;
  }

  const getRiscoColor = (risco: number) => {
    if (risco < 0.3) return "bg-emerald-500";
    if (risco < 0.5) return "bg-yellow-400";
    if (risco <= 0.7) return "bg-orange-500";
    return "bg-red-600";
  };

  const getBadgeClass = (alerta: string) => {
    switch (alerta) {
      case "CRÍTICO": return "bg-red-100 text-red-800 border-red-300";
      case "ATENÇÃO": return "bg-amber-100 text-amber-800 border-amber-300";
      default: return "bg-emerald-100 text-emerald-800 border-emerald-300";
    }
  };

  return (
    <div className="overflow-x-auto w-full border border-slate-200 rounded-lg">
      <table className="w-full text-left text-sm whitespace-nowrap">
        <thead className="bg-slate-50 text-slate-500 text-xs uppercase tracking-wider border-b border-slate-200">
          <tr>
            <th className="px-4 py-3 font-semibold text-center w-20">Posição</th>
            <th className="px-4 py-3 font-semibold">Aeronave (NS)</th>
            <th className="px-4 py-3 font-semibold w-1/3">Risco de Atraso</th>
            <th className="px-4 py-3 font-semibold text-center">Alerta</th>
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-slate-100">
          {data.map((item) => {
            const isCritico = item.alerta === 'CRÍTICO';
            return (
              <tr 
                key={item.ns_aviao} 
                className={`transition-colors ${isCritico ? 'bg-red-50 hover:bg-red-100/70' : 'hover:bg-slate-50'}`}
              >
                <td className="px-4 py-3 text-center font-mono font-bold text-slate-600">
                  {item.posicao}º
                </td>
                <td className="px-4 py-3 font-bold text-slate-800">
                  {item.ns_aviao}
                </td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono w-10 text-right">
                      {(item.risco_atraso * 100).toFixed(1)}%
                    </span>
                    <div className="w-full bg-slate-200 rounded-full h-2">
                      <div 
                        className={`h-2 rounded-full ${getRiscoColor(item.risco_atraso)}`} 
                        style={{ width: `${Math.min(100, Math.max(0, item.risco_atraso * 100))}%` }}
                      ></div>
                    </div>
                  </div>
                </td>
                <td className="px-4 py-3 text-center">
                  <span className={`border px-2 py-1 rounded text-[10px] font-bold uppercase tracking-wider ${getBadgeClass(item.alerta)}`}>
                    {item.alerta}
                  </span>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
};
