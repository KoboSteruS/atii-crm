import { Settings, Database, Trash2 } from 'lucide-react';
import { User, Company } from '../types';

interface SettingsViewProps {
  users: User[];
  companies: Company[];
  onUpdate: () => void;
}

export function SettingsView({ users, companies, onUpdate }: SettingsViewProps) {
  const handleExportData = () => {
    const data = {
      users,
      companies,
      exportDate: new Date().toISOString(),
    };

    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `crm-backup-${new Date().toISOString().split('T')[0]}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const stats = {
    users: users.length,
    companies: companies.length,
    actions: 0, // TODO: загружать из API
    tasks: 0, // TODO: загружать из API
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="font-semibold text-gray-900">Настройки</h2>
        <p className="text-gray-600">Управление системой и данными</p>
      </div>

      {/* Statistics */}
      <div className="bg-white p-6 rounded-lg border border-gray-200">
        <h3 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <Database className="w-5 h-5" />
          Статистика базы данных
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="p-4 bg-gray-50 rounded-lg">
            <div className="text-sm text-gray-600 mb-1">Пользователей</div>
            <div className="font-semibold text-gray-900">{stats.users}</div>
          </div>
          <div className="p-4 bg-gray-50 rounded-lg">
            <div className="text-sm text-gray-600 mb-1">Компаний</div>
            <div className="font-semibold text-gray-900">{stats.companies}</div>
          </div>
          <div className="p-4 bg-gray-50 rounded-lg">
            <div className="text-sm text-gray-600 mb-1">Действий</div>
            <div className="font-semibold text-gray-900">{stats.actions}</div>
          </div>
          <div className="p-4 bg-gray-50 rounded-lg">
            <div className="text-sm text-gray-600 mb-1">Задач</div>
            <div className="font-semibold text-gray-900">{stats.tasks}</div>
          </div>
        </div>
      </div>

      {/* Data Management */}
      <div className="bg-white p-6 rounded-lg border border-gray-200">
        <h3 className="font-semibold text-gray-900 mb-4">Управление данными</h3>
        <div className="space-y-3">
          <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div>
              <div className="font-medium text-gray-900">Экспорт данных</div>
              <div className="text-sm text-gray-600">Скачать все данные в JSON формате</div>
            </div>
            <button
              onClick={handleExportData}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              Экспортировать
            </button>
          </div>
        </div>
      </div>

      {/* Info */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
        <div className="flex items-start gap-3">
          <Settings className="w-5 h-5 text-blue-600 mt-0.5" />
          <div>
            <h4 className="font-semibold text-blue-900 mb-2">Информация о системе</h4>
            <div className="text-sm text-blue-800 space-y-1">
              <p>• Все данные хранятся в SQLite базе данных</p>
              <p>• Данные сохраняются автоматически при каждом изменении</p>
              <p>• Audit log действий нельзя редактировать или удалять</p>
              <p>• Экспортируйте данные регулярно для резервного копирования</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
