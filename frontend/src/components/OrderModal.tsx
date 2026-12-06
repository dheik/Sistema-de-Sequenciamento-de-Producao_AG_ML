import React, { useEffect } from 'react';
import { X } from 'lucide-react';
import { OrdersTable } from './OrdersTable';
import type { OrdemProducao } from '../api';

interface OrderModalProps {
  isOpen: boolean;
  onClose: () => void;
  title: string;
  orders: OrdemProducao[];
}

export const OrderModal: React.FC<OrderModalProps> = ({ isOpen, onClose, title, orders }) => {
  // Fecha com ESC
  useEffect(() => {
    const handleEsc = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    if (isOpen) {
      window.addEventListener('keydown', handleEsc);
    }
    return () => window.removeEventListener('keydown', handleEsc);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div className="bg-white rounded-lg shadow-2xl w-full max-w-6xl max-h-[90vh] flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-200">
        
        {/* Modal Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 bg-slate-50">
          <h2 className="text-xl font-bold text-slate-800">{title}</h2>
          <button 
            onClick={onClose}
            className="p-1 text-slate-400 hover:text-slate-600 hover:bg-slate-200 rounded-md transition-colors"
          >
            <X className="w-6 h-6" />
          </button>
        </div>
        
        {/* Modal Body */}
        <div className="flex-1 overflow-auto bg-slate-50">
          <OrdersTable orders={orders} />
        </div>
        
      </div>
    </div>
  );
};
