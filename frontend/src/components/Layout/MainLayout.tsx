import React, { useState } from 'react';
import { Layout } from 'antd';
import Header from './Header';
import Sidebar from './Sidebar';
import { tokenManager } from '../../services/api';
import './MainLayout.css';

const { Content } = Layout;

interface MainLayoutProps {
  children: React.ReactNode;
}

const MainLayout: React.FC<MainLayoutProps> = ({ children }) => {
  const [collapsed, setCollapsed] = useState(false);

  const handleLogout = () => {
    tokenManager.removeToken();
    localStorage.removeItem('user');
    window.location.href = '/login';
  };

  const userName = localStorage.getItem('user')
    ? JSON.parse(localStorage.getItem('user') || '{}').username
    : undefined;

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header userName={userName} onLogout={handleLogout} />
      <Layout>
        <Sidebar collapsed={collapsed} onCollapse={setCollapsed} />
        <Content style={{ padding: '24px', background: '#f0f2f5' }}>
          {children}
        </Content>
      </Layout>
    </Layout>
  );
};

export default MainLayout;
