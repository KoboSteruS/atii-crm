import { useState } from 'react';
import { User, Company, CompanyStatus, ActionType, CallResultData, MeetingData, ClosureData } from '../types';
import { STATUS_FLOW } from '../lib/constants';
import { createCompany, createActivity, createMeeting, closeCompany, deleteCompany } from '../lib/api';
import { canManagerWorkWithCompany, determineNewStatus, validateActionData } from '../lib/business-logic';
import { Plus, Search, Eye, Phone, Calendar, FileText, CheckCircle, Trash2 } from 'lucide-react';
import { CompanyModal } from './CompanyModal';
import { CallActionModal } from './CallActionModal';
import { MeetingActionModal } from './MeetingActionModal';
import { CloseActionModal } from './CloseActionModal';
import { CompanyDetailsModal } from './CompanyDetailsModal';

interface CompaniesViewProps {
  currentUser: User;
  companies: Company[];
  users: User[];
  onUpdate: () => void;
}

export function CompaniesView({ currentUser, companies, users, onUpdate }: CompaniesViewProps) {
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<CompanyStatus | 'ALL'>('ALL');
  const [showNewCompanyModal, setShowNewCompanyModal] = useState(false);
  const [showCallModal, setShowCallModal] = useState(false);
  const [showMeetingModal, setShowMeetingModal] = useState(false);
  const [showCloseModal, setShowCloseModal] = useState(false);
  const [showDetailsModal, setShowDetailsModal] = useState(false);
  const [selectedCompany, setSelectedCompany] = useState<Company | null>(null);

  // Filter companies
  let filteredCompanies: Company[] = companies;

  // Managers see only their companies + free NEW companies
  if (currentUser.role === 'manager') {
    filteredCompanies = companies.filter(c => 
      c.assigned_user_id === currentUser.id || 
      (c.status === 'new' && !c.assigned_user_id)
    );
  }

  if (searchQuery) {
    filteredCompanies = filteredCompanies.filter(c =>
      c.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (c.industry && c.industry.toLowerCase().includes(searchQuery.toLowerCase()))
    );
  }

  if (statusFilter !== 'ALL') {
    filteredCompanies = filteredCompanies.filter(c => c.status === statusFilter);
  }

  // Sort by updated_at desc
  filteredCompanies.sort((a, b) => 
    new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()
  );

  const handleCreateCompany = async (data: Omit<Company, 'id' | 'created_at' | 'updated_at'>) => {
    try {
      await createCompany({
        name: data.name,
        industry: data.industry,
        source: data.source,
        notes: data.notes,
        phone: data.phone,
        email: data.email,
        website: data.website,
        address: data.address,
        contact_person_name: data.contact_person_name,
        contact_person_position: data.contact_person_position,
        contact_person_phone: data.contact_person_phone,
        contact_person_email: data.contact_person_email,
        purpose: data.purpose,
      });
      setShowNewCompanyModal(false);
      onUpdate();
    } catch (error: any) {
      console.error('❌ Ошибка создания компании:', error);
      alert(`Ошибка: ${error.message}`);
    }
  };

  const handleCallAction = async (callData: CallResultData) => {
    if (!selectedCompany) return;

    try {
      // Создаём активность типа "call"
      // Backend сам определит outcome на основе result
      const outcomeMap: Record<string, 'no_answer' | 'busy' | 'callback' | 'connected' | 'wrong_number' | 'not_interested'> = {
        'no_answer': 'no_answer',
        'busy': 'busy',
        'callback': 'callback',
        'answered': 'connected',
        'wrong_number': 'wrong_number',
        'not_interested': 'not_interested',
      };

      await createActivity(selectedCompany.id, {
        type: 'call',
        outcome: outcomeMap[callData.result] || 'no_answer',
        comment: callData.notes,
        meta: {
          duration: callData.duration,
        },
      });

      setShowCallModal(false);
      setSelectedCompany(null);
      onUpdate();
    } catch (error: any) {
      console.error('❌ Ошибка создания активности:', error);
      alert(`Ошибка: ${error.message}`);
    }
  };

  const handleMeetingAction = async (meetingData: MeetingData) => {
    if (!selectedCompany) return;

    try {
      await createMeeting(selectedCompany.id, {
        scheduled_at: meetingData.scheduled_at,
        format: meetingData.format,
      });

      setShowMeetingModal(false);
      setSelectedCompany(null);
      onUpdate();
    } catch (error: any) {
      console.error('❌ Ошибка создания встречи:', error);
      alert(`Ошибка: ${error.message}`);
    }
  };

  const handleCloseAction = async (closureData: ClosureData) => {
    if (!selectedCompany) return;

    try {
      await closeCompany(selectedCompany.id, {
        result: closureData.result,
        reason: closureData.reason,
      });

      setShowCloseModal(false);
      setSelectedCompany(null);
      onUpdate();
    } catch (error: any) {
      console.error('❌ Ошибка закрытия компании:', error);
      alert(`Ошибка: ${error.message}`);
    }
  };

  const getStatusConfig = (status: CompanyStatus) => {
    return STATUS_FLOW.find(s => s.name === status);
  };

  const canUserWorkWith = (company: Company): boolean => {
    if (currentUser.role !== 'manager') return true;
    const check = canManagerWorkWithCompany(company, currentUser.id);
    return check.allowed;
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="font-semibold text-gray-900">Компании</h2>
          <p className="text-gray-600">Управление клиентской базой</p>
        </div>
        {(currentUser.role === 'admin' || currentUser.role === 'manager') && (
          <button
            onClick={() => setShowNewCompanyModal(true)}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            <Plus className="w-4 h-4" />
            Добавить компанию
          </button>
        )}
      </div>

      {/* Filters */}
      <div className="flex gap-4">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            placeholder="Поиск по названию или отрасли..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value as CompanyStatus | 'ALL')}
          className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="ALL">Все статусы</option>
          {STATUS_FLOW.map(status => (
            <option key={status.name} value={status.name}>
              {status.label}
            </option>
          ))}
        </select>
      </div>

      {/* Companies Table */}
      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50 border-b border-gray-200">
            <tr>
              <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">Компания</th>
              <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">Отрасль</th>
              <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">Статус</th>
              <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">Ответственный</th>
              <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">Обновлено</th>
              <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">Действия</th>
            </tr>
          </thead>
          <tbody>
            {filteredCompanies.length === 0 ? (
              <tr>
                <td colSpan={6} className="text-center py-12 text-gray-600">
                  Компаний не найдено
                </td>
              </tr>
            ) : (
              filteredCompanies.map(company => {
                const statusConfig = getStatusConfig(company.status);
                const assignedUser = users.find(u => u.id === company.assigned_user_id);
                const updatedDate = new Date(company.updated_at);
                const daysAgo = Math.floor((Date.now() - updatedDate.getTime()) / (24 * 60 * 60 * 1000));
                const canWork = canUserWorkWith(company);

                return (
                  <tr key={company.id} className="border-b border-gray-100 hover:bg-gray-50">
                    <td className="py-3 px-4">
                      <div className="font-medium text-gray-900">{company.name}</div>
                      <div className="text-sm text-gray-600">{company.source}</div>
                    </td>
                    <td className="py-3 px-4 text-gray-700">{company.industry}</td>
                    <td className="py-3 px-4">
                      <span className={`inline-flex px-3 py-1 rounded-full text-sm font-medium text-white ${statusConfig?.color}`}>
                        {statusConfig?.label}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-gray-700">
                      {assignedUser?.name || <span className="text-gray-400 italic">Свободна</span>}
                    </td>
                    <td className="py-3 px-4">
                      <div className="text-gray-700">{updatedDate.toLocaleDateString('ru-RU')}</div>
                      {daysAgo > 0 && (
                        <div className={`text-sm ${daysAgo > 7 ? 'text-red-600' : 'text-gray-500'}`}>
                          {daysAgo} дн. назад
                        </div>
                      )}
                    </td>
                    <td className="py-3 px-4">
                      <div className="flex gap-2">
                        <button
                          onClick={() => {
                            setSelectedCompany(company);
                            setShowDetailsModal(true);
                          }}
                          className="p-2 text-gray-700 bg-gray-100 rounded hover:bg-gray-200 transition-colors"
                          title="Просмотр"
                        >
                          <Eye className="w-4 h-4" />
                        </button>

                        {canWork && company.status !== 'closed' && (
                          <>
                            {/* Call button */}
                            {(company.status === 'new' || company.status === 'in_progress') && (
                              <button
                                onClick={() => {
                                  setSelectedCompany(company);
                                  setShowCallModal(true);
                                }}
                                className="p-2 text-white bg-blue-600 rounded hover:bg-blue-700 transition-colors"
                                title="Позвонить"
                              >
                                <Phone className="w-4 h-4" />
                              </button>
                            )}

                            {/* Meeting button */}
                            {company.status === 'in_progress' && (
                              <button
                                onClick={() => {
                                  setSelectedCompany(company);
                                  setShowMeetingModal(true);
                                }}
                                className="p-2 text-white bg-purple-600 rounded hover:bg-purple-700 transition-colors"
                                title="Назначить встречу"
                              >
                                <Calendar className="w-4 h-4" />
                              </button>
                            )}

                            {/* Close button */}
                            {company.status !== 'new' && (
                              <button
                                onClick={() => {
                                  setSelectedCompany(company);
                                  setShowCloseModal(true);
                                }}
                                className="p-2 text-white bg-green-600 rounded hover:bg-green-700 transition-colors"
                                title="Завершить"
                              >
                                <CheckCircle className="w-4 h-4" />
                              </button>
                            )}
                          </>
                        )}
                        
                        {/* Delete button - только для админа */}
                        {currentUser.role === 'admin' && (
                          <button
                            onClick={async () => {
                              if (confirm(`Удалить компанию "${company.name}"? Это действие нельзя отменить!`)) {
                                try {
                                  await deleteCompany(company.id);
                                  onUpdate();
                                } catch (error: any) {
                                  console.error('❌ Ошибка удаления компании:', error);
                                  alert(`Ошибка: ${error.message}`);
                                }
                              }
                            }}
                            className="p-2 text-white bg-red-600 rounded hover:bg-red-700 transition-colors"
                            title="Удалить"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Modals */}
      {showNewCompanyModal && (
        <CompanyModal
          currentUser={currentUser}
          users={users}
          onClose={() => setShowNewCompanyModal(false)}
          onSubmit={handleCreateCompany}
        />
      )}

      {showCallModal && selectedCompany && (
        <CallActionModal
          company={selectedCompany}
          onClose={() => {
            setShowCallModal(false);
            setSelectedCompany(null);
          }}
          onSubmit={handleCallAction}
        />
      )}

      {showMeetingModal && selectedCompany && (
        <MeetingActionModal
          company={selectedCompany}
          onClose={() => {
            setShowMeetingModal(false);
            setSelectedCompany(null);
          }}
          onSubmit={handleMeetingAction}
        />
      )}

      {showCloseModal && selectedCompany && (
        <CloseActionModal
          company={selectedCompany}
          onClose={() => {
            setShowCloseModal(false);
            setSelectedCompany(null);
          }}
          onSubmit={handleCloseAction}
        />
      )}

      {showDetailsModal && selectedCompany && (
        <CompanyDetailsModal
          company={selectedCompany}
          users={users}
          onClose={() => {
            setShowDetailsModal(false);
            setSelectedCompany(null);
          }}
        />
      )}
    </div>
  );
}
