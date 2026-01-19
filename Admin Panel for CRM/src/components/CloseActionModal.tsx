import { useState } from 'react';
import { Company, ClosureData, ClosureResult } from '../types';
import { X, CheckCircle } from 'lucide-react';

interface CloseActionModalProps {
  company: Company;
  onClose: () => void;
  onSubmit: (data: ClosureData) => void;
}

export function CloseActionModal({ company, onClose, onSubmit }: CloseActionModalProps) {
  const [result, setResult] = useState<ClosureResult>('success');
  const [reason, setReason] = useState('');
  const [amount, setAmount] = useState<number>(0);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (reason.trim().length < 10) {
      alert('Причина должна быть не менее 10 символов');
      return;
    }

    if (result === 'success' && amount <= 0) {
      alert('Укажите сумму сделки');
      return;
    }

    const data: ClosureData = {
      result,
      reason: reason.trim(),
      amount: result === 'success' ? amount : undefined,
    };

    onSubmit(data);
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-2xl w-full">
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-green-100 rounded-lg">
              <CheckCircle className="w-5 h-5 text-green-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Завершить работу</h3>
              <p className="text-sm text-gray-600">{company.name}</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Результат *
            </label>
            <div className="grid grid-cols-2 gap-3">
              <button
                type="button"
                onClick={() => setResult('success')}
                className={`px-4 py-3 rounded-lg border-2 transition-all ${
                  result === 'success'
                    ? 'border-green-600 bg-green-50 text-green-700'
                    : 'border-gray-200 bg-white text-gray-700 hover:border-gray-300'
                }`}
              >
                ✅ Успешно закрыто
              </button>
              <button
                type="button"
                onClick={() => setResult('fail')}
                className={`px-4 py-3 rounded-lg border-2 transition-all ${
                  result === 'fail'
                    ? 'border-red-600 bg-red-50 text-red-700'
                    : 'border-gray-200 bg-white text-gray-700 hover:border-gray-300'
                }`}
              >
                ❌ Отказ
              </button>
            </div>
          </div>

          {result === 'success' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Сумма сделки (₽) *
              </label>
              <input
                type="number"
                required
                value={amount}
                onChange={(e) => setAmount(parseInt(e.target.value) || 0)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                placeholder="500000"
                min="1"
              />
            </div>
          )}

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {result === 'success' ? 'Условия сделки *' : 'Причина отказа *'}
            </label>
            <textarea
              required
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              rows={5}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 resize-none"
              placeholder={
                result === 'success'
                  ? 'Что договорились? Условия оплаты? Когда старт?'
                  : 'Почему отказались? Что можно было сделать лучше?'
              }
            />
            <p className="text-sm text-gray-500 mt-1">
              Минимум 10 символов. Будьте максимально конкретны.
            </p>
          </div>

          {result === 'success' && (
            <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
              <p className="text-sm text-green-800">
                🎉 Отлично! Сделка будет закрыта как успешная.
              </p>
            </div>
          )}

          {result === 'fail' && (
            <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
              <p className="text-sm text-red-800">
                ⚠️ Компания будет закрыта. Убедитесь, что указали причину отказа для анализа.
              </p>
            </div>
          )}

          <div className="flex gap-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
            >
              Отмена
            </button>
            <button
              type="submit"
              disabled={reason.trim().length < 10 || (result === 'success' && amount <= 0)}
              className={`flex-1 px-4 py-2 text-white rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed ${
                result === 'success'
                  ? 'bg-green-600 hover:bg-green-700'
                  : 'bg-red-600 hover:bg-red-700'
              }`}
            >
              {result === 'success' ? 'Закрыть сделку' : 'Зафиксировать отказ'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
