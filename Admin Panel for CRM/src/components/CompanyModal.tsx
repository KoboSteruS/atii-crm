import { useState } from 'react';
import { User, Company } from '../types';
import { X } from 'lucide-react';

interface CompanyModalProps {
  currentUser: User;
  users: User[];
  onClose: () => void;
  onSubmit: (data: Omit<Company, 'id' | 'created_at' | 'updated_at'>) => void;
}

export function CompanyModal({ currentUser, users, onClose, onSubmit }: CompanyModalProps) {
  const managers = users.filter(u => u.role === 'manager');

  const [formData, setFormData] = useState({
    name: '',
    industry: '',
    source: '',
    assigned_user_id: currentUser.role === 'manager' ? currentUser.id : (managers[0]?.id || null),
    
    // Контактная информация
    phone: '',
    email: '',
    website: '',
    address: '',
    
    // Контактное лицо
    contact_person_name: '',
    contact_person_position: '',
    contact_person_phone: '',
    contact_person_email: '',
    
    // Цель
    purpose: '',
    notes: '',
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({
      ...formData,
      current_status: 'NEW',
    });
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-6">
      <div className="bg-white rounded-lg w-full max-w-5xl max-h-[90vh] flex flex-col shadow-xl">
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200 flex-shrink-0">
          <h3 className="text-lg font-semibold text-gray-900">Новая компания</h3>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="flex flex-col flex-1 overflow-hidden">
          <div className="px-6 py-6 space-y-6 overflow-y-auto flex-1">
          {/* Основная информация */}
          <div className="space-y-4">
            <h4 className="font-semibold text-gray-900 text-base border-b pb-2">📋 Основная информация</h4>
            
            <div className="grid grid-cols-2 gap-4">
              <div className="col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Название компании *
                </label>
                <input
                  type="text"
                  required
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="ООО &quot;Ромашка&quot;"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Отрасль *
                </label>
                <input
                  type="text"
                  required
                  value={formData.industry}
                  onChange={(e) => setFormData({ ...formData, industry: e.target.value })}
                  className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="IT, Производство, Торговля"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Источник *
                </label>
                <select
                  required
                  value={formData.source}
                  onChange={(e) => setFormData({ ...formData, source: e.target.value })}
                  className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">Выберите источник</option>
                  <option value="Холодный звонок">Холодный звонок</option>
                  <option value="Email рассылка">Email рассылка</option>
                  <option value="Сайт">Сайт</option>
                  <option value="Рекомендация">Рекомендация</option>
                  <option value="Конференция">Конференция</option>
                  <option value="Соцсети">Соцсети</option>
                  <option value="Другое">Другое</option>
                </select>
              </div>
            </div>
          </div>

          {/* Контактная информация компании */}
          <div className="space-y-4">
            <h4 className="font-semibold text-gray-900 text-base border-b pb-2">📞 Контактная информация компании</h4>
            
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Телефон
                </label>
                <input
                  type="tel"
                  value={formData.phone}
                  onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                  className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="+7 (495) 123-45-67"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Email
                </label>
                <input
                  type="email"
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="info@company.ru"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Сайт
                </label>
                <input
                  type="url"
                  value={formData.website}
                  onChange={(e) => setFormData({ ...formData, website: e.target.value })}
                  className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="https://company.ru"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Адрес
                </label>
                <input
                  type="text"
                  value={formData.address}
                  onChange={(e) => setFormData({ ...formData, address: e.target.value })}
                  className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="г. Москва, ул. Ленина, д. 1"
                />
              </div>
            </div>
          </div>

          {/* Контактное лицо (ЛПР) */}
          <div className="space-y-4">
            <h4 className="font-semibold text-gray-900 text-base border-b pb-2">👤 Контактное лицо (ЛПР)</h4>
            
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  ФИО
                </label>
                <input
                  type="text"
                  value={formData.contact_person_name}
                  onChange={(e) => setFormData({ ...formData, contact_person_name: e.target.value })}
                  className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Иванов Иван Иванович"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Должность
                </label>
                <input
                  type="text"
                  value={formData.contact_person_position}
                  onChange={(e) => setFormData({ ...formData, contact_person_position: e.target.value })}
                  className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Генеральный директор"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Телефон контакта
                </label>
                <input
                  type="tel"
                  value={formData.contact_person_phone}
                  onChange={(e) => setFormData({ ...formData, contact_person_phone: e.target.value })}
                  className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="+7 (916) 123-45-67"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Email контакта
                </label>
                <input
                  type="email"
                  value={formData.contact_person_email}
                  onChange={(e) => setFormData({ ...formData, contact_person_email: e.target.value })}
                  className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="ivanov@company.ru"
                />
              </div>
            </div>
          </div>

          {/* Цель работы */}
          <div className="space-y-4">
            <h4 className="font-semibold text-gray-900 text-base border-b pb-2">🎯 Цель работы с компанией</h4>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Что предлагаем / Цель звонка
              </label>
              <textarea
                value={formData.purpose}
                onChange={(e) => setFormData({ ...formData, purpose: e.target.value })}
                className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Например: Предложить внедрение CRM-системы для автоматизации продаж"
                rows={3}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Дополнительные заметки
              </label>
              <textarea
                value={formData.notes}
                onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Любая дополнительная информация..."
                rows={3}
              />
            </div>
          </div>

          {/* Назначение менеджера */}
          {currentUser.role !== 'manager' && (
            <div className="space-y-4">
              <h4 className="font-semibold text-gray-900 text-base border-b pb-2">👥 Назначение</h4>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Ответственный менеджер
                </label>
                <select
                  value={formData.assigned_user_id || ''}
                  onChange={(e) => setFormData({ ...formData, assigned_user_id: e.target.value || null })}
                  className="w-full px-4 py-3 text-base border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">Не назначен (свободная компания)</option>
                  {managers.map(manager => (
                    <option key={manager.id} value={manager.id}>
                      {manager.name}
                    </option>
                  ))}
                </select>
                <p className="text-sm text-gray-500 mt-2">
                  💡 Свободные компании может взять любой менеджер при первом звонке
                </p>
              </div>
            </div>
          )}

          </div>
          
          <div className="flex gap-4 px-6 py-5 border-t border-gray-200 bg-gray-50 flex-shrink-0">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-6 py-3 text-base border border-gray-300 text-gray-700 rounded-lg hover:bg-white transition-colors font-medium"
            >
              Отмена
            </button>
            <button
              type="submit"
              className="flex-1 px-6 py-3 text-base bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
            >
              Создать
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}