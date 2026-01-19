import { useState } from 'react';
import { Company, MeetingData, MeetingFormat } from '../types';
import { MEETING_FORMAT_LABELS } from '../lib/constants';
import { X, Calendar } from 'lucide-react';

interface MeetingActionModalProps {
  company: Company;
  onClose: () => void;
  onSubmit: (data: MeetingData) => void;
}

export function MeetingActionModal({ company, onClose, onSubmit }: MeetingActionModalProps) {
  const tomorrow = new Date();
  tomorrow.setDate(tomorrow.getDate() + 1);
  tomorrow.setHours(10, 0, 0, 0);

  const [scheduledAt, setScheduledAt] = useState(tomorrow.toISOString().slice(0, 16));
  const [format, setFormat] = useState<MeetingFormat>('offline');
  const [notes, setNotes] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (notes.trim().length < 10) {
      alert('Комментарий должен быть не менее 10 символов');
      return;
    }

    const data: MeetingData = {
      scheduled_at: new Date(scheduledAt).toISOString(),
      format,
      notes: notes.trim(),
    };

    onSubmit(data);
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-2xl w-full">
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-purple-100 rounded-lg">
              <Calendar className="w-5 h-5 text-purple-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Назначить встречу</h3>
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
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Дата и время встречи *
            </label>
            <input
              type="datetime-local"
              required
              value={scheduledAt}
              onChange={(e) => setScheduledAt(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
              min={new Date().toISOString().slice(0, 16)}
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Формат встречи *
            </label>
            <div className="grid grid-cols-2 gap-3">
              {Object.entries(MEETING_FORMAT_LABELS).map(([value, label]) => (
                <button
                  key={value}
                  type="button"
                  onClick={() => setFormat(value as MeetingFormat)}
                  className={`px-4 py-3 rounded-lg border-2 transition-all ${
                    format === value
                      ? 'border-purple-600 bg-purple-50 text-purple-700'
                      : 'border-gray-200 bg-white text-gray-700 hover:border-gray-300'
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Цель встречи *
            </label>
            <textarea
              required
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              rows={4}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 resize-none"
              placeholder="Что планируете обсудить? Какие вопросы решить?"
            />
            <p className="text-sm text-gray-500 mt-1">
              Минимум 10 символов.
            </p>
          </div>

          <div className="p-4 bg-purple-50 border border-purple-200 rounded-lg">
            <p className="text-sm text-purple-800">
              📅 После назначения встречи компания автоматически перейдёт в статус "Встреча"
            </p>
          </div>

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
              className="flex-1 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Назначить встречу
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
