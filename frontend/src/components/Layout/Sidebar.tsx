import React from 'react';
import { Layout, Menu } from 'antd';
import type { MenuProps } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  DatabaseOutlined,
  MessageOutlined,
  FileTextOutlined,
  QuestionCircleOutlined,
} from '@ant-design/icons';
import './Sidebar.css';

const { Sider } = Layout;

interface SidebarProps {
  collapsed?: boolean;
  onCollapse?: (collapsed: boolean) => void;
}

const Sidebar: React.FC<SidebarProps> = ({ collapsed = false, onCollapse }) => {
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems: MenuProps['items'] = [
    {
      key: '/',
      icon: <DatabaseOutlined />,
      label: '首页',
    },
    {
      key: '/knowledge-base',
      icon: <FileTextOutlined />,
      label: '知识库管理',
    },
    {
      key: '/qa',
      icon: <MessageOutlined />,
      label: '智能问答',
    },
  ];

  const handleMenuClick: MenuProps['onClick'] = ({ key }) => {
    navigate(key);
  };

  // Get current selected key based on pathname
  const getSelectedKey = () => {
    const path = location.pathname;
    // Exact match
    if (path === '/' || path === '/knowledge-base' || path === '/qa') {
      return [path];
    }
    // Default to home
    return ['/'];
  };

  return (
    <Sider
      collapsible
      collapsed={collapsed}
      onCollapse={onCollapse}
      width={250}
      className="app-sidebar"
      theme="light"
    >
      <Menu
        mode="inline"
        selectedKeys={getSelectedKey()}
        onClick={handleMenuClick}
        items={menuItems}
        className="sidebar-menu"
      />
    </Sider>
  );
};

export default Sidebar;
