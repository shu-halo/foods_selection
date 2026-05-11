import { useEffect } from 'react';
import { Outlet, useNavigate, Link, useLocation } from 'react-router-dom';
import { Layout, Menu, Button, Avatar, Dropdown, Space } from 'antd';
import {
  HomeOutlined, UserOutlined, ExperimentOutlined, UnorderedListOutlined,
  StarOutlined, BookOutlined, DashboardOutlined, LogoutOutlined, MenuOutlined,
} from '@ant-design/icons';
import { useAuthStore } from '@/store/authStore';

const { Header, Content, Footer } = Layout;

const menuItems = [
  { key: '/', icon: <HomeOutlined />, label: '首页' },
  { key: '/diagnosis', icon: <ExperimentOutlined />, label: '症状自辨' },
  { key: '/recommendations', icon: <StarOutlined />, label: '智能推荐' },
  { key: '/recipes', icon: <UnorderedListOutlined />, label: '药膳浏览' },
  { key: '/diary', icon: <BookOutlined />, label: '饮食日记' },
  { key: '/dashboard', icon: <DashboardOutlined />, label: '健康看板' },
];

export default function MainLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, isAuthenticated, fetchUser, logout } = useAuthStore();

  useEffect(() => {
    if (isAuthenticated && !user) {
      fetchUser().catch(() => navigate('/login'));
    }
  }, [isAuthenticated]);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const userMenuItems = [
    { key: 'profile', icon: <UserOutlined />, label: '健康档案', onClick: () => navigate('/profile') },
    { type: 'divider' as const },
    { key: 'logout', icon: <LogoutOutlined />, label: '退出登录', onClick: handleLogout },
  ];

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 24px', background: '#fff', boxShadow: '0 2px 8px rgba(0,0,0,0.06)' }}>
        <Link to="/" style={{ fontSize: 20, fontWeight: 'bold', color: '#52c41a', textDecoration: 'none' }}>
          🌿 药膳食养
        </Link>
        <Menu
          mode="horizontal"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{ flex: 1, marginLeft: 40, border: 'none' }}
        />
        {isAuthenticated ? (
          <Dropdown menu={{ items: userMenuItems }}>
            <Space style={{ cursor: 'pointer' }}>
              <Avatar icon={<UserOutlined />} style={{ backgroundColor: '#52c41a' }} />
              <span>{user?.username || '用户'}</span>
            </Space>
          </Dropdown>
        ) : (
          <Space>
            <Button type="primary" onClick={() => navigate('/login')}>登录</Button>
            <Button onClick={() => navigate('/register')}>注册</Button>
          </Space>
        )}
      </Header>
      <Content style={{ padding: '24px', maxWidth: 1200, margin: '0 auto', width: '100%' }}>
        <Outlet />
      </Content>
      <Footer style={{ textAlign: 'center', color: '#999' }}>
        药膳食养智能平台 ©2026 — 基于中医辨证施膳理论
      </Footer>
    </Layout>
  );
}
