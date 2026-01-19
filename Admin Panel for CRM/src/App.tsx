import { useEffect, useState } from 'react';
import { User } from './types';
import { 
  getCurrentUser as getAPICurrentUser,
  getCompanies as getAPICompanies,
  getUsers as getAPIUsers,
  isAuthenticated,
  logout as apiLogout
} from './lib/api';
import { Layout } from './components/Layout';
import { LoginView } from './components/LoginView';
import { Dashboard } from './components/Dashboard';
import { CompaniesView } from './components/CompaniesView';
import { UsersView } from './components/UsersView';
import { SettingsView } from './components/SettingsView';

export default function App() {
  const [currentUser, setCurrentUserState] = useState<User | null>(null);
  const [currentView, setCurrentView] = useState('dashboard');
  const [refreshKey, setRefreshKey] = useState(0);
  const [loading, setLoading] = useState(true);
  const [companies, setCompanies] = useState<any[]>([]);
  const [users, setUsers] = useState<any[]>([]);

  // Проверка авторизации при загрузке
  useEffect(() => {
    const checkAuth = async () => {
      console.log('🔍 Проверка авторизации...');
      
      if (!isAuthenticated()) {
        console.log('❌ Не авторизован - показываем логин');
        setLoading(false);
        return;
      }

      try {
        console.log('📡 Загружаем данные пользователя...');
        const user = await getAPICurrentUser();
        console.log('✅ Пользователь загружен:', user);
        setCurrentUserState(user);
        
        // Загружаем начальные данные
        await loadData();
      } catch (error) {
        console.error('❌ Ошибка загрузки пользователя:', error);
        setCurrentUserState(null);
      } finally {
        setLoading(false);
      }
    };

    checkAuth();
  }, []);

  // Загрузка данных
  const loadData = async () => {
    try {
      console.log('📡 Загружаем компании и пользователей...');
      const [companiesData, usersData] = await Promise.all([
        getAPICompanies(),
        getAPIUsers().catch(() => []) // Если нет прав - пустой массив
      ]);
      console.log('✅ Данные загружены:', { companies: companiesData.length, users: usersData.length });
      setCompanies(companiesData);
      setUsers(usersData);
    } catch (error) {
      console.error('❌ Ошибка загрузки данных:', error);
    }
  };

  const handleLogin = async () => {
    console.log('🔐 Успешный вход - загружаем данные...');
    try {
      const user = await getAPICurrentUser();
      console.log('✅ Пользователь после логина:', user);
      setCurrentUserState(user);
      await loadData();
    } catch (error) {
      console.error('❌ Ошибка после логина:', error);
    }
  };

  const handleLogout = async () => {
    console.log('🚪 Выход из системы...');
    try {
      await apiLogout();
      console.log('✅ Выход выполнен');
    } catch (error) {
      console.error('❌ Ошибка выхода:', error);
    }
    setCurrentUserState(null);
    setCurrentView('dashboard');
    setCompanies([]);
    setUsers([]);
  };

  const handleUpdate = async () => {
    console.log('🔄 Обновление данных...');
    await loadData();
    setRefreshKey(prev => prev + 1);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Загрузка...</p>
        </div>
      </div>
    );
  }

  if (!currentUser) {
    return <LoginView onLogin={handleLogin} />;
  }

  return (
    <Layout
      currentUser={currentUser}
      currentView={currentView}
      onViewChange={setCurrentView}
      onLogout={handleLogout}
    >
      {currentView === 'dashboard' && (
        <Dashboard
          key={refreshKey}
          currentUser={currentUser}
          companies={companies}
          users={users}
          actions={[]} // TODO: загружать actions
        />
      )}

      {currentView === 'companies' && (
        <CompaniesView
          key={refreshKey}
          currentUser={currentUser}
          companies={companies}
          users={users}
          onUpdate={handleUpdate}
        />
      )}

      {currentView === 'users' && (
        <UsersView
          key={refreshKey}
          currentUser={currentUser}
          users={users}
          onUpdate={handleUpdate}
        />
      )}

      {currentView === 'settings' && (
        <SettingsView
          key={refreshKey}
          users={users}
          companies={companies}
          onUpdate={handleUpdate}
        />
      )}
    </Layout>
  );
}
