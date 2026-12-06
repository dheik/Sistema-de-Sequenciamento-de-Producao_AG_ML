import React from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine
} from 'recharts';

interface Props {
  historico: number[];
  makespan_fifo: number;
}

export const ConvergenceChart: React.FC<Props> = ({ historico, makespan_fifo }) => {
  if (!historico || historico.length === 0) return null;

  const data = historico.map((val, idx) => ({
    geracao: idx + 1,
    makespan: val
  }));

  // Encontrar o min e max para melhor visualização do eixo Y
  const allValues = [...historico, makespan_fifo];
  const minVal = Math.floor(Math.min(...allValues) * 0.95);
  const maxVal = Math.ceil(Math.max(...allValues) * 1.05);

  return (
    <div className="w-full h-72">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart
          data={data}
          margin={{
            top: 5,
            right: 20,
            left: -10,
            bottom: 5,
          }}
        >
          <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E2E8F0" />
          <XAxis 
            dataKey="geracao" 
            tick={{ fontSize: 12, fill: '#64748B' }} 
            axisLine={{ stroke: '#CBD5E1' }}
            tickLine={false}
          />
          <YAxis 
            domain={[minVal, maxVal]} 
            tick={{ fontSize: 12, fill: '#64748B' }} 
            axisLine={false}
            tickLine={false}
          />
          <Tooltip 
            contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
            labelStyle={{ fontWeight: 'bold', color: '#334155' }}
            formatter={(value: any) => [Number(value).toFixed(1), 'Makespan']}
          />
          <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
          
          <ReferenceLine 
            y={makespan_fifo} 
            stroke="#EF4444" 
            strokeDasharray="5 5" 
            label={{ position: 'top', value: 'FIFO', fill: '#EF4444', fontSize: 12, fontWeight: 'bold' }} 
          />
          
          <Line 
            name="AG + ML"
            type="monotone" 
            dataKey="makespan" 
            stroke="#0E1C59" 
            strokeWidth={3}
            dot={false}
            activeDot={{ r: 6, strokeWidth: 0 }}
            animationDuration={1500}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};
