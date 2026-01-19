import { User } from '../types';
import { ROLE_LABELS } from '../lib/constants';
import { LogOut, LayoutDashboard, Building2, Users, Settings } from 'lucide-react';

interface LayoutProps {
  children: React.ReactNode;
  currentUser: User;
  currentView: string;
  onViewChange: (view: string) => void;
  onLogout: () => void;
}

export function Layout({ children, currentUser, currentView, onViewChange, onLogout }: LayoutProps) {
  const menuItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard, roles: ['admin', 'lead', 'manager'] },
    { id: 'companies', label: 'Компании', icon: Building2, roles: ['admin', 'lead', 'manager'] },
    { id: 'users', label: 'Пользователи', icon: Users, roles: ['admin', 'lead'] },
    { id: 'settings', label: 'Настройки', icon: Settings, roles: ['admin'] },
  ];

  const visibleMenuItems = menuItems.filter(item => item.roles.includes(currentUser.role));

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="px-6 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold tracking-wider" style={{
                background: 'linear-gradient(90deg, #e5e5e5 0%, #dc2626 50%, #e5e5e5 100%)',
                WebkitBackgroundClip: 'text',
                backgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
                textShadow: '0 0 20px rgba(220, 38, 38, 0.5)',
                letterSpacing: '0.1em'
              }}>
                ATII CRM
              </h1>
              <p className="text-xs text-gray-500 tracking-widest uppercase">Управление продажами</p>
            </div>
            <div className="flex items-center gap-4">
              <div className="text-right">
                <div className="font-medium text-gray-900">{currentUser.name}</div>
                <div className="text-sm text-gray-600">{ROLE_LABELS[currentUser.role]}</div>
              </div>
              <button
                onClick={onLogout}
                className="p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
                title="Выйти"
              >
                <LogOut className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>
      </header>

      <div className="flex">
        {/* Sidebar */}
        <aside className="w-64 bg-white border-r border-gray-200 min-h-[calc(100vh-73px)]">
          <nav className="p-4">
            <ul className="space-y-1">
              {visibleMenuItems.map(item => {
                const Icon = item.icon;
                return (
                  <li key={item.id}>
                    <button
                      onClick={() => onViewChange(item.id)}
                      className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all ${
                        currentView === item.id
                          ? 'bg-red-600 text-white font-semibold'
                          : 'text-gray-700 hover:bg-gray-100'
                      }`}
                      style={currentView === item.id ? {
                        boxShadow: '0 0 10px rgba(220, 38, 38, 0.5), 0 0 20px rgba(220, 38, 38, 0.3)',
                        borderLeft: '3px solid #dc2626'
                      } : {}}
                    >
                      <Icon className="w-5 h-5" />
                      <span className="font-medium">{item.label}</span>
                    </button>
                  </li>
                );
              })}
            </ul>
          </nav>
        </aside>

        {/* Main Content */}
        <main className="flex-1 p-8">
          {children}
        </main>
      </div>
    </div>
  );
}
