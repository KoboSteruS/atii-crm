import { User, Company, Action } from '../types';
import { STATUS_FLOW, ACTION_TYPE_LABELS } from '../lib/constants';
import { TrendingUp, Users, Building2, Clock, CheckCircle2, XCircle } from 'lucide-react';

interface DashboardProps {
  currentUser: User;
  companies: Company[];
  users: User[];
  actions: Action[];
}

export function Dashboard({ currentUser, companies, users, actions }: DashboardProps) {

  // Filter companies based on role
  const userCompanies = currentUser.role === 'manager'
    ? companies.filter(c => c.assigned_user_id === currentUser.id)
    : companies;

  // Statistics
  const totalCompanies = userCompanies.length;
  const wonDeals = userCompanies.filter(c => c.status === 'closed').length;
  const lostDeals = 0; // Will need closures table to differentiate
  const activeCompanies = userCompanies.filter(c => c.status !== 'closed').length;

  // Companies by status
  const companiesByStatus = STATUS_FLOW.map(status => ({
    status: status.label,
    count: userCompanies.filter(c => c.status === status.name).length,
    color: status.color,
  }));

  // Recent actions
  const recentActions = actions
    .filter(a => currentUser.role === 'manager' ? a.user_id === currentUser.id : true)
    .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
    .slice(0, 10);

  // Stuck companies (no updates in 7 days)
  const sevenDaysAgo = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000);
  const stuckCompanies = userCompanies.filter(c => {
    const updated = new Date(c.updated_at);
    return updated < sevenDaysAgo && c.status !== 'closed';
  });

  // Manager performance (for leads and admins)
  const managerStats = currentUser.role !== 'manager' ? users
    .filter(u => u.role === 'manager')
    .map(manager => {
      const managerCompanies = companies.filter(c => c.assigned_user_id === manager.id);
      const managerActions = actions.filter(a => a.user_id === manager.id);
      return {
        name: manager.name,
        companies: managerCompanies.length,
        won: managerCompanies.filter(c => c.status === 'closed').length,
        active: managerCompanies.filter(c => c.status !== 'closed').length,
        actionsThisWeek: managerActions.filter(a => {
          const actionDate = new Date(a.created_at);
          const weekAgo = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000);
          return actionDate > weekAgo;
        }).length,
      };
    }) : [];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="font-semibold text-gray-900">Dashboard</h2>
        <p className="text-gray-600">Общая статистика и активность</p>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-blue-50 rounded-lg">
              <Building2 className="w-6 h-6 text-blue-600" />
            </div>
            <div>
              <div className="text-sm text-gray-600">Всего компаний</div>
              <div className="font-semibold text-gray-900">{totalCompanies}</div>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-yellow-50 rounded-lg">
              <Clock className="w-6 h-6 text-yellow-600" />
            </div>
            <div>
              <div className="text-sm text-gray-600">В работе</div>
              <div className="font-semibold text-gray-900">{activeCompanies}</div>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-green-50 rounded-lg">
              <CheckCircle2 className="w-6 h-6 text-green-600" />
            </div>
            <div>
              <div className="text-sm text-gray-600">Закрыто успешно</div>
              <div className="font-semibold text-gray-900">{wonDeals}</div>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-red-50 rounded-lg">
              <XCircle className="w-6 h-6 text-red-600" />
            </div>
            <div>
              <div className="text-sm text-gray-600">Отказы</div>
              <div className="font-semibold text-gray-900">{lostDeals}</div>
            </div>
          </div>
        </div>
      </div>

      {/* Status Distribution */}
      <div className="bg-white p-6 rounded-lg border border-gray-200">
        <h3 className="font-semibold text-gray-900 mb-4">Распределение по статусам</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-4">
          {companiesByStatus.map(item => (
            <div key={item.status} className="text-center">
              <div className={`${item.color} text-white font-semibold text-2xl py-3 rounded-lg mb-2`}>
                {item.count}
              </div>
              <div className="text-sm text-gray-600">{item.status}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Stuck Companies Alert */}
      {stuckCompanies.length > 0 && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-6">
          <div className="flex items-start gap-3">
            <Clock className="w-5 h-5 text-red-600 mt-0.5" />
            <div className="flex-1">
              <h3 className="font-semibold text-red-900 mb-2">
                Внимание! Зависшие компании ({stuckCompanies.length})
              </h3>
              <p className="text-sm text-red-700 mb-3">
                Эти компании не обновлялись более 7 дней
              </p>
              <div className="space-y-2">
                {stuckCompanies.slice(0, 5).map(company => {
                  const assignedUser = users.find(u => u.id === company.assigned_user_id);
                  const daysStuck = Math.floor(
                    (Date.now() - new Date(company.updated_at).getTime()) / (24 * 60 * 60 * 1000)
                  );
                  return (
                    <div key={company.id} className="flex items-center justify-between bg-white p-3 rounded border border-red-200">
                      <div>
                        <div className="font-medium text-gray-900">{company.name}</div>
                        <div className="text-sm text-gray-600">
                          Ответственный: {assignedUser?.name || 'Не назначен'}
                        </div>
                      </div>
                      <div className="text-sm font-medium text-red-600">
                        {daysStuck} дн. без обновлений
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Manager Performance */}
      {currentUser.role !== 'manager' && managerStats.length > 0 && (
        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <h3 className="font-semibold text-gray-900 mb-4">Эффективность менеджеров</h3>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">Менеджер</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-600">Компаний</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-600">В работе</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-600">Закрыто</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-600">Действий за неделю</th>
                </tr>
              </thead>
              <tbody>
                {managerStats.map((stat, idx) => (
                  <tr key={idx} className="border-b border-gray-100">
                    <td className="py-3 px-4 font-medium text-gray-900">{stat.name}</td>
                    <td className="py-3 px-4 text-right text-gray-700">{stat.companies}</td>
                    <td className="py-3 px-4 text-right text-gray-700">{stat.active}</td>
                    <td className="py-3 px-4 text-right text-green-600 font-medium">{stat.won}</td>
                    <td className="py-3 px-4 text-right">
                      <span className={`inline-flex px-2 py-1 rounded text-sm font-medium ${
                        stat.actionsThisWeek > 10 ? 'bg-green-50 text-green-700' :
                        stat.actionsThisWeek > 5 ? 'bg-yellow-50 text-yellow-700' :
                        'bg-red-50 text-red-700'
                      }`}>
                        {stat.actionsThisWeek}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Recent Activity */}
      <div className="bg-white p-6 rounded-lg border border-gray-200">
        <h3 className="font-semibold text-gray-900 mb-4">Последние действия</h3>
        <div className="space-y-3">
          {recentActions.length === 0 ? (
            <p className="text-gray-600 text-center py-8">Нет действий</p>
          ) : (
            recentActions.map(action => {
              const company = companies.find(c => c.id === action.company_id);
              const user = users.find(u => u.id === action.user_id);
              const actionDate = new Date(action.created_at);
              const timeAgo = getTimeAgo(actionDate);

              return (
                <div key={action.id} className="flex items-start gap-3 p-4 bg-gray-50 rounded-lg">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="font-medium text-gray-900">{user?.name}</span>
                      <span className="text-gray-400">•</span>
                      <span className="text-sm text-gray-600">{company?.name}</span>
                    </div>
                    <div className="text-sm text-gray-700 mb-1">
                      {ACTION_TYPE_LABELS[action.action_type]}
                      {action.status_from && action.status_to && (
                        <span className="text-gray-500">
                          {' '}• {STATUS_FLOW.find(s => s.name === action.status_from)?.label} → {STATUS_FLOW.find(s => s.name === action.status_to)?.label}
                        </span>
                      )}
                    </div>
                    {action.comment && (
                      <p className="text-sm text-gray-600">{action.comment}</p>
                    )}
                  </div>
                  <div className="text-sm text-gray-500">{timeAgo}</div>
                </div>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
}

function getTimeAgo(date: Date): string {
  const seconds = Math.floor((Date.now() - date.getTime()) / 1000);
  
  if (seconds < 60) return 'только что';
  if (seconds < 3600) return `${Math.floor(seconds / 60)} мин. назад`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)} ч. назад`;
  if (seconds < 604800) return `${Math.floor(seconds / 86400)} дн. назад`;
  
  return date.toLocaleDateString('ru-RU');
}