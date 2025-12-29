import React from 'react';
import { Layout, Button, Space, Typography, Avatar } from 'antd';
import { LogoutOutlined, UserOutlined } from '@ant-design/icons';
import { Link, useNavigate } from 'react-router-dom';
import './Header.css';

const { Header: AntHeader } = Layout;
const { Title } = Typography;

interface HeaderProps {
  userName?: string;
  onLogout?: () => void;
}

const Header: React.FC<HeaderProps> = ({ userName, onLogout }) => {
  const navigate = useNavigate();

  const handleLogout = () => {
    if (onLogout) {
      onLogout();
    }
    // Clear auth data
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    navigate('/login');
  };

  return (
    <AntHeader className="app-header">
      <div className="header-content">
        <div className="header-left">
          <Link to="/" className="logo-link">
            <Title level={3} className="app-title">
              Quiz RAG
            </Title>
          </Link>
          <Space size="large" className="nav-links">
            <Link to="/knowledge-base" className="nav-link">
              Knowledge Base
            </Link>
            <Link to="/qa" className="nav-link">
              Q&A
            </Link>
          </Space>
        </div>

        <div className="header-right">
          <Space size="middle">
            {userName && (
              <Space>
                <Avatar icon={<UserOutlined />} />
                <span className="user-name">{userName}</span>
              </Space>
            )}
            <Button
              type="text"
              icon={<LogoutOutlined />}
              onClick={handleLogout}
              className="logout-button"
            >
              Logout
            </Button>
          </Space>
        </div>
      </div>
    </AntHeader>
  );
};

export default Header;
