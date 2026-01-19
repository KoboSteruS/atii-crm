import { Company, User } from '../types';
import { STATUS_FLOW } from '../lib/constants';
import { X, Calendar, User as UserIcon, TrendingUp, Phone, Mail, Globe, MapPin, Briefcase, Target } from 'lucide-react';

interface CompanyDetailsModalProps {
  company: Company;
  users: User[];
  onClose: () => void;
}

export function CompanyDetailsModal({ company, users, onClose }: CompanyDetailsModalProps) {
  const assignedUser = users.find(u => u.id === company.assigned_user_id);
  const currentStatusConfig = STATUS_FLOW.find(s => s.name === company.status);

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-hidden flex flex-col">
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div>
            <h3 className="font-semibold text-gray-900">{company.name}</h3>
            <p className="text-sm text-gray-600">{company.industry}</p>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {/* Основная информация */}
          <div>
            <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
              <TrendingUp className="w-5 h-5" />
              Основная информация
            </h4>
            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 bg-gray-50 rounded-lg">
                <div className="text-sm text-gray-600 mb-1">Статус</div>
                <span className={`inline-flex px-3 py-1 rounded-full text-sm font-medium text-white ${currentStatusConfig?.color}`}>
                  {currentStatusConfig?.label}
                </span>
              </div>

              <div className="p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center gap-2 text-sm text-gray-600 mb-1">
                  <UserIcon className="w-4 h-4" />
                  Ответственный
                </div>
                <div className="font-medium text-gray-900">{assignedUser?.name || 'Не назначен'}</div>
              </div>

              <div className="p-4 bg-gray-50 rounded-lg">
                <div className="text-sm text-gray-600 mb-1">Отрасль</div>
                <div className="font-medium text-gray-900">{company.industry || '—'}</div>
              </div>

              <div className="p-4 bg-gray-50 rounded-lg">
                <div className="text-sm text-gray-600 mb-1">Источник</div>
                <div className="font-medium text-gray-900">{company.source || '—'}</div>
              </div>

              <div className="p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center gap-2 text-sm text-gray-600 mb-1">
                  <Calendar className="w-4 h-4" />
                  Дата создания
                </div>
                <div className="font-medium text-gray-900">
                  {new Date(company.created_at).toLocaleDateString('ru-RU')}
                </div>
              </div>

              <div className="p-4 bg-gray-50 rounded-lg">
                <div className="text-sm text-gray-600 mb-1">Последнее обновление</div>
                <div className="font-medium text-gray-900">
                  {new Date(company.updated_at).toLocaleDateString('ru-RU')}
                </div>
              </div>
            </div>
          </div>

          {/* Контактная информация компании */}
          {(company.phone || company.email || company.website || company.address) && (
            <div>
              <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
                <Phone className="w-5 h-5" />
                Контактная информация
              </h4>
              <div className="grid grid-cols-2 gap-4">
                {company.phone && (
                  <div className="p-4 bg-gray-50 rounded-lg">
                    <div className="flex items-center gap-2 text-sm text-gray-600 mb-1">
                      <Phone className="w-4 h-4" />
                      Телефон
                    </div>
                    <a href={`tel:${company.phone}`} className="font-medium text-blue-600 hover:underline">
                      {company.phone}
                    </a>
                  </div>
                )}

                {company.email && (
                  <div className="p-4 bg-gray-50 rounded-lg">
                    <div className="flex items-center gap-2 text-sm text-gray-600 mb-1">
                      <Mail className="w-4 h-4" />
                      Email
                    </div>
                    <a href={`mailto:${company.email}`} className="font-medium text-blue-600 hover:underline">
                      {company.email}
                    </a>
                  </div>
                )}

                {company.website && (
                  <div className="p-4 bg-gray-50 rounded-lg">
                    <div className="flex items-center gap-2 text-sm text-gray-600 mb-1">
                      <Globe className="w-4 h-4" />
                      Сайт
                    </div>
                    <a href={company.website} target="_blank" rel="noopener noreferrer" className="font-medium text-blue-600 hover:underline">
                      {company.website}
                    </a>
                  </div>
                )}

                {company.address && (
                  <div className="p-4 bg-gray-50 rounded-lg col-span-2">
                    <div className="flex items-center gap-2 text-sm text-gray-600 mb-1">
                      <MapPin className="w-4 h-4" />
                      Адрес
                    </div>
                    <div className="font-medium text-gray-900">{company.address}</div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Контактное лицо */}
          {(company.contact_person_name || company.contact_person_phone || company.contact_person_email) && (
            <div>
              <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
                <Briefcase className="w-5 h-5" />
                Контактное лицо (ЛПР)
              </h4>
              <div className="grid grid-cols-2 gap-4">
                {company.contact_person_name && (
                  <div className="p-4 bg-gray-50 rounded-lg">
                    <div className="text-sm text-gray-600 mb-1">ФИО</div>
                    <div className="font-medium text-gray-900">{company.contact_person_name}</div>
                  </div>
                )}

                {company.contact_person_position && (
                  <div className="p-4 bg-gray-50 rounded-lg">
                    <div className="text-sm text-gray-600 mb-1">Должность</div>
                    <div className="font-medium text-gray-900">{company.contact_person_position}</div>
                  </div>
                )}

                {company.contact_person_phone && (
                  <div className="p-4 bg-gray-50 rounded-lg">
                    <div className="flex items-center gap-2 text-sm text-gray-600 mb-1">
                      <Phone className="w-4 h-4" />
                      Телефон
                    </div>
                    <a href={`tel:${company.contact_person_phone}`} className="font-medium text-blue-600 hover:underline">
                      {company.contact_person_phone}
                    </a>
                  </div>
                )}

                {company.contact_person_email && (
                  <div className="p-4 bg-gray-50 rounded-lg">
                    <div className="flex items-center gap-2 text-sm text-gray-600 mb-1">
                      <Mail className="w-4 h-4" />
                      Email
                    </div>
                    <a href={`mailto:${company.contact_person_email}`} className="font-medium text-blue-600 hover:underline">
                      {company.contact_person_email}
                    </a>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Цель работы */}
          {company.purpose && (
            <div>
              <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
                <Target className="w-5 h-5" />
                Цель работы с компанией
              </h4>
              <div className="p-4 bg-blue-50 rounded-lg">
                <p className="text-gray-900">{company.purpose}</p>
              </div>
            </div>
          )}

          {/* Дополнительные заметки */}
          {company.notes && (
            <div>
              <h4 className="font-semibold text-gray-900 mb-3">📝 Заметки</h4>
              <div className="p-4 bg-gray-50 rounded-lg">
                <p className="text-gray-900 whitespace-pre-wrap">{company.notes}</p>
              </div>
            </div>
          )}
        </div>

        <div className="p-6 border-t border-gray-200">
          <button
            onClick={onClose}
            className="w-full px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
          >
            Закрыть
          </button>
        </div>
      </div>
    </div>
  );
}
