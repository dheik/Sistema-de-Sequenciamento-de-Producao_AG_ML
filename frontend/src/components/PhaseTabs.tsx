import React from 'react';

interface PhaseTabsProps {
  fases: string[];
  activeFase: string;
  onFaseChange: (fase: string) => void;
}

export const PhaseTabs: React.FC<PhaseTabsProps> = ({ fases, activeFase, onFaseChange }) => {
  return (
    <div className="w-full bg-slate-50 border-b border-slate-200 pt-2 flex-shrink-0">
      <div className="max-w-full mx-auto px-6">
        <div className="flex space-x-8 overflow-x-auto scrollbar-hide">
          <button
            onClick={() => onFaseChange('')}
            className={`whitespace-nowrap pb-3 border-b-2 text-sm transition-all tracking-wide
              ${activeFase === '' 
                ? 'border-blue-600 text-blue-600 font-bold' 
                : 'border-transparent text-slate-500 hover:text-slate-800'
              }`}
          >
            TODAS AS FASES
          </button>
          
          {fases.map((fase) => (
            <button
              key={fase}
              onClick={() => onFaseChange(fase)}
              className={`whitespace-nowrap pb-3 border-b-2 text-sm transition-all tracking-wide uppercase
                ${activeFase === fase 
                  ? 'border-blue-600 text-blue-600 font-bold' 
                  : 'border-transparent text-slate-500 hover:text-slate-800'
                }`}
            >
              {fase}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};
