import { useState } from 'react';
import { Company, CallResultData, CallResult } from '../types';
import { CALL_RESULT_LABELS } from '../lib/constants';
import { X, Phone } from 'lucide-react';

interface CallActionModalProps {
  company: Company;
  onClose: () => void;
  onSubmit: (data: CallResultData) => void;
}

export function CallActionModal({ company, onClose, onSubmit }: CallActionModalProps) {
  const [callResult, setCallResult] = useState<CallResult>('answered');
  const [duration, setDuration] = useState<number>(0);
  const [notes, setNotes] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (notes.trim().length < 10) {
      alert('Комментарий должен быть не менее 10 символов');
      return;
    }

    const data: CallResultData = {
      result: callResult,
      duration: duration || undefined,
      notes: notes.trim(),
    };

    onSubmit(data);
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-2xl w-full">
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-blue-100 rounded-lg">
              <Phone className="w-5 h-5 text-blue-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Звонок</h3>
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
              Результат звонка *
            </label>
            <div className="grid grid-cols-2 gap-3">
              {Object.entries(CALL_RESULT_LABELS).map(([value, label]) => (
                <button
                  key={value}
                  type="button"
                  onClick={() => setCallResult(value as CallResult)}
                  className={`px-4 py-3 rounded-lg border-2 transition-all ${
                    callResult === value
                      ? 'border-blue-600 bg-blue-50 text-blue-700'
                      : 'border-gray-200 bg-white text-gray-700 hover:border-gray-300'
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>

          {callResult === 'answered' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Длительность (секунды)
              </label>
              <input
                type="number"
                value={duration}
                onChange={(e) => setDuration(parseInt(e.target.value) || 0)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="180"
                min="0"
              />
            </div>
          )}

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Что обсудили? *
            </label>
            <textarea
              required
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              rows={5}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
              placeholder={
                callResult === 'answered'
                  ? 'С кем говорили? Какие договоренности? Следующие шаги?'
                  : 'Почему не дозвонились? Когда повторить?'
              }
            />
            <p className="text-sm text-gray-500 mt-1">
              Минимум 10 символов. Будьте конкретны.
            </p>
          </div>

          {callResult === 'answered' && company.current_status === 'NEW' && (
            <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
              <p className="text-sm text-green-800">
                ✅ При успешном дозвоне компания автоматически перейдёт в статус "В работе"
              </p>
            </div>
          )}

          {callResult !== 'answered' && (
            <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
              <p className="text-sm text-yellow-800">
                ⚠️ Статус компании не изменится. Звонок будет записан в историю.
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
              disabled={notes.trim().length < 10}
              className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Сохранить звонок
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
