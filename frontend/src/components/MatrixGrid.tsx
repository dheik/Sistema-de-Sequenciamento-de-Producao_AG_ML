import React, { useState, useMemo } from 'react';
import type { OrdemProducao } from '../api';
import { OrderModal } from './OrderModal';

interface MatrixGridProps {
  orders: OrdemProducao[];
  loading: boolean;
}

const HIERARQUIA_FASES: Record<string, string[]> = {
  "MONTAGEM FINAL": [
    "JUNÇÃO ASA / ASA",
    "EQUIPAGEM DE ASA (Sistemas, Cablagens e Comandos)",
    "PINTURA DE EMPENAGENS",
    "EQUIPAGEM DE EMPENAGEM (Vertical e Horizontal)",
    "JUNÇÃO ASA / FUSELAGEM (Integração Estrutural)",
    "MONTAGEM FINAL 1 (Sistemas Elétricos e Power On)",
    "MONTAGEM FINAL 2 (Sistemas Hidráulicos e Cabine)",
    "MONTAGEM FINAL 3 (Motores, Pressurização e Pesagem)",
    "PREPARAÇÃO PARA VOO",
    "PINTURA EXTERNA",
    "PEÇAS CONFIGURÁVEIS",
    "Outros"
  ]
};

export const MatrixGrid: React.FC<MatrixGridProps> = ({ orders, loading }) => {
  const [selectedCell, setSelectedCell] = useState<{
    ns: string;
    peca: string;
    orders: OrdemProducao[];
  } | null>(null);

  // Processamento dos dados
  const { avioes, ordensMapeadas } = useMemo(() => {
    if (!orders || orders.length === 0) return { avioes: [], ordensMapeadas: {} };

    const avioesSet = new Set<string>();
    
    // map[ParentPhase][RowName][ns_aviao] = OrdemProducao[]
    const mapMapeadas: Record<string, Record<string, Record<string, OrdemProducao[]>>> = {};

    // Preparar estrutura base para ordens mapeadas
    Object.entries(HIERARQUIA_FASES).forEach(([macro, subs]) => {
      mapMapeadas[macro] = {};
      subs.forEach(sub => {
        mapMapeadas[macro][sub] = {};
      });
    });

    // Inverter hierarquia para facilitar a busca
    const subToMacro: Record<string, string> = {};
    Object.entries(HIERARQUIA_FASES).forEach(([macro, subs]) => {
      subs.forEach(sub => subToMacro[sub.toUpperCase()] = macro);
    });

    orders.forEach(o => {
      if (!o.ns_aviao || o.ns_aviao === 'Indefinido') return;
      avioesSet.add(o.ns_aviao);
      
      const subfaseNormalizada = (o.sub_fase || 'Não Classificado').trim();
      const macroFaseReal = subToMacro[subfaseNormalizada.toUpperCase()];

      // Se a subfase estiver na nova hierarquia, colocamos nela
      if (macroFaseReal && mapMapeadas[macroFaseReal]?.[subfaseNormalizada]) {
         if (!mapMapeadas[macroFaseReal][subfaseNormalizada][o.ns_aviao]) {
             mapMapeadas[macroFaseReal][subfaseNormalizada][o.ns_aviao] = [];
         }
         mapMapeadas[macroFaseReal][subfaseNormalizada][o.ns_aviao].push(o);
      }
    });

    const avioes = Array.from(avioesSet).sort((a, b) => {
      if (a === 'S/ NS') return 1;
      if (b === 'S/ NS') return -1;
      return parseInt(a) - parseInt(b);
    });
    return { avioes, ordensMapeadas: mapMapeadas };
  }, [orders]);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-[#0E1C59]"></div>
        <span className="ml-3 text-slate-500 font-medium">Processando Matriz...</span>
      </div>
    );
  }

  if (orders.length === 0 || avioes.length === 0) {
    return (
      <div className="p-12 text-center bg-white rounded-lg border border-slate-200">
        <p className="text-slate-500 text-lg">Nenhum dado encontrado para a fase selecionada.</p>
      </div>
    );
  }

  const RenderCell = ({ aviao, subfase, cellOrders }: { aviao: string, subfase: string, cellOrders: OrdemProducao[] }) => {
      const temOrdem = cellOrders.length > 0;
      if (!temOrdem) {
        return (
          <td className="border-b border-r border-slate-200 w-[115px] min-w-[115px] p-1 align-middle bg-white/50">
             <div className="flex items-center justify-center h-full w-full">
               <span className="text-slate-200">-</span>
             </div>
          </td>
        );
      }

      // Dicionário de Status mapeado para classes Tailwind (Abordagem Clean/Minimalista)
      const STATUS_PRIORITY: Record<string, { weight: number; color: string }> = {
        // NÍVEL 1: CRÍTICOS (Vermelho)
        "FALTA": { weight: 1, color: "bg-white border-slate-200 border-l-[3px] border-l-red-500 text-slate-800" },
        "TRAVADA": { weight: 1, color: "bg-white border-slate-200 border-l-[3px] border-l-red-500 text-slate-800" },
        "QUALIDADE": { weight: 1, color: "bg-white border-slate-200 border-l-[3px] border-l-red-500 text-slate-800" },
        "PANE ROTEIRO": { weight: 1, color: "bg-white border-slate-200 border-l-[3px] border-l-red-500 text-slate-800" },
        "FORNECER": { weight: 1, color: "bg-white border-slate-200 border-l-[3px] border-l-red-500 text-slate-800" },

        // NÍVEL 2: ATENÇÃO (Amarelo/Âmbar)
        "AG. PAGAMENTO": { weight: 2, color: "bg-white border-slate-200 border-l-[3px] border-l-amber-400 text-slate-700" },
        "AG. RODADA DE LINHA": { weight: 2, color: "bg-white border-slate-200 border-l-[3px] border-l-amber-400 text-slate-700" },
        "EXTERNA": { weight: 2, color: "bg-white border-slate-200 border-l-[3px] border-l-amber-400 text-slate-700" },
        "ANALISAR": { weight: 2, color: "bg-white border-slate-200 border-l-[3px] border-l-amber-400 text-slate-700" },
        "ENCERRAR": { weight: 2, color: "bg-white border-slate-200 border-l-[3px] border-l-amber-400 text-slate-700" },

        // NÍVEL 3: AÇÃO NECESSÁRIA (Azul)
        "LIBERAR": { weight: 3, color: "bg-white border-slate-200 border-l-[3px] border-l-blue-400 text-slate-700" },
        "EXECUTAR": { weight: 3, color: "bg-white border-slate-200 border-l-[3px] border-l-blue-400 text-slate-700" },
        "FLEGAR": { weight: 3, color: "bg-white border-slate-200 border-l-[3px] border-l-blue-400 text-slate-700" },

        // NÍVEL 4: FLUINDO / OK (Verde)
        "EM EXECUÇÃO": { weight: 4, color: "bg-white border-slate-200 border-l-[3px] border-l-emerald-400 text-slate-700" },

        // ⚪ FALLBACK / NÃO MAPEADO (Cinza neutro)
        "DEFAULT": { weight: 5, color: "bg-white border-slate-200 border-l-[3px] border-l-slate-300 text-slate-600" }
      };

      // Função auxiliar para aplicar a cor (trata vazios e garante o uppercase)
      const getStatusColor = (statusText: string | undefined) => {
        if (!statusText || statusText.trim() === "") {
          return "bg-slate-50 text-slate-400 border-slate-200 border-l-[3px] border-l-transparent"; // Células vazias
        }
        let key = statusText.toUpperCase().trim();
        if (key.includes("EXECU")) key = "EM EXECUÇÃO";
        
        return STATUS_PRIORITY[key]?.color || STATUS_PRIORITY["DEFAULT"].color;
      };

      // Retorna o peso numérico do status (Menor = Mais Crítico)
      const getStatusPriority = (statusText: string | undefined) => {
        let key = (statusText || "").toUpperCase().trim();
        if (key.includes("EXECU")) key = "EM EXECUÇÃO";
        return STATUS_PRIORITY[key]?.weight ?? 5;
      };

      // Pega a ordem mais crítica (menor peso = mais crítico) para ditar a cor da célula
      const mostCriticalOrder = cellOrders.reduce((prev, curr) => {
        return getStatusPriority(curr.status) < getStatusPriority(prev.status) ? curr : prev;
      }, cellOrders[0]);

      let mainStatusKey = (mostCriticalOrder.status || "").toUpperCase().trim();
      if (mainStatusKey.includes("EXECU")) mainStatusKey = "EM EXECUÇÃO";
      
      const mainStatus = mainStatusKey || "SEM STATUS";
      const pipoDate = mostCriticalOrder.data_pipo && mostCriticalOrder.data_pipo.trim() !== '' ? mostCriticalOrder.data_pipo : '';
      
      // Conta quantas ordens têm ESSE EXATO status crítico que puxou a cor
      const countCritical = cellOrders.filter(o => {
         let k = (o.status || "").toUpperCase().trim();
         if (k.includes("EXECU")) k = "EM EXECUÇÃO";
         return k === mainStatusKey;
      }).length;

      const displayLabel = countCritical > 1 ? `${mainStatus} (${countCritical})` : mainStatus;

      const corClass = getStatusColor(mainStatus);
      const isCritical = getStatusPriority(mainStatus) === 1;
      
      let indicator = null;
      if (isCritical) {
        indicator = <div className="w-2 h-2 rounded-full bg-red-500 mr-1.5 shadow-[0_0_5px_rgba(239,68,68,0.6)] animate-pulse shrink-0"></div>;
      }

      return (
        <td className="border-b border-r border-slate-200 w-[115px] min-w-[115px] p-1 align-middle bg-white">
          <div 
            onClick={() => setSelectedCell({ ns: aviao, peca: subfase, orders: cellOrders })}
            className={`w-full h-11 flex flex-col items-center justify-center rounded-md cursor-pointer border shadow-sm ${corClass} hover:shadow hover:-translate-y-[1px] transition-all duration-200 active:scale-95`}
            title={`${cellOrders.length} ordens no total. Clique para detalhar.`}
          >
            <div className="flex items-center justify-center w-full px-1">
               {indicator}
               <span className="font-bold text-[9px] tracking-wide max-w-full truncate uppercase" title={displayLabel}>
                 {displayLabel}
               </span>
            </div>
            {pipoDate && <span className="text-[11px] font-semibold opacity-85 mt-0.5 font-mono">{pipoDate}</span>}
          </div>
        </td>
      );
  };

  return (
    <>
      <div className="overflow-auto w-full h-full max-h-[88vh] relative border border-slate-200 rounded-xl shadow-md bg-white">
        <table className="w-max min-w-full table-fixed border-collapse">
          <thead className="sticky top-0 z-40 shadow-md">
            <tr>
              {/* Cabeçalho do Eixo Y (Fixo) */}
              <th className="sticky left-0 z-50 bg-[#0E1C59] border-b border-r border-[#0a1440] w-[260px] min-w-[260px] py-2 px-3 text-left text-xs font-semibold text-white tracking-wide">
                FASES
              </th>
              {/* Eixo X (Aviões) */}
              {avioes.map((aviao) => (
                <th key={aviao} className="border-b border-r border-[#0a1440] bg-[#12236b] w-[115px] min-w-[115px] p-2 text-center text-sm font-bold text-white shadow-inner">
                  <span className="text-[10px] text-white/70 font-medium block mb-0.5 tracking-wider uppercase">Aeronave</span>
                  {aviao}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {/* Hierarquia Oficial */}
            {Object.entries(HIERARQUIA_FASES).map(([macroFase, subFases]) => (
              <React.Fragment key={`macro-${macroFase}`}>
                {subFases.map((subFase) => {
                  const match = subFase.match(/^(.*?)(?:\s*\((.*?)\))?$/);
                  const mainText = match ? match[1].trim() : subFase;
                  const secondaryText = match && match[2] ? match[2].trim() : null;

                  return (
                    <tr key={subFase} className="hover:bg-[#0E1C59]/5 transition-colors group">
                      <th className="sticky left-0 z-30 bg-white group-hover:bg-[#0E1C59]/5 border-b border-r border-slate-300 w-[260px] min-w-[260px] py-1.5 px-3 text-left whitespace-normal shadow-[1px_0_0_0_#cbd5e1] leading-tight">
                        <div className="flex flex-col">
                          <span className="text-[12px] text-slate-800 font-bold">{mainText}</span>
                          {secondaryText && (
                             <span className="text-[10px] text-slate-400 font-medium mt-0.5 leading-snug">{secondaryText}</span>
                          )}
                        </div>
                      </th>
                      {avioes.map((aviao) => (
                        <RenderCell 
                          key={aviao} 
                          aviao={aviao} 
                          subfase={subFase} 
                          cellOrders={ordensMapeadas[macroFase]?.[subFase]?.[aviao] || []} 
                        />
                      ))}
                    </tr>
                  );
                })}
              </React.Fragment>
            ))}
          </tbody>
        </table>
      </div>

      <OrderModal 
        isOpen={!!selectedCell} 
        onClose={() => setSelectedCell(null)}
        title={selectedCell ? `Avião ${selectedCell.ns} - ${selectedCell.peca}` : ''}
        orders={selectedCell?.orders || []}
      />
    </>
  );
};
