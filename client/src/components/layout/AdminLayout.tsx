import { useEffect } from 'react';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import { Layout, Menu } from 'antd';
import {
  DashboardOutlined, UnorderedListOutlined, ExperimentOutlined,
  ApartmentOutlined, OrderedListOutlined, MedicineBoxOutlined,
} from '@ant-design/icons';
import { useAuthStore } from '@/store/authStore';

const { Sider, Content, Header } = Layout;

const menuItems = [
  { key: '/admin', icon: <DashboardOutlined />, label: '管理概览' },
  { key: '/admin/recipes', icon: <UnorderedListOutlined />, label: '药膳管理' },
  { key: '/admin/herbs', icon: <MedicineBoxOutlined />, label: '药材管理' },
  { key: '/admin/ingredients', icon: <ExperimentOutlined />, label: '食材管理' },
  { key: '/admin/syndromes', icon: <ApartmentOutlined />, label: '证型管理' },
  { key: '/admin/rules', icon: <OrderedListOutlined />, label: '规则管理' },
];

export default function AdminLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, fetchUser } = useAuthStore();

  useEffect(() => {
    if (!user) {
      fetchUser().catch(() => navigate('/login'));
    } else if (user.role !== 'admin') {
      navigate('/');
    }
  }, [user]);

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider width={220} theme="dark">
        <div style={{ height: 64, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#fff', fontSize: 18, fontWeight: 'bold' }}>
          🌿 后台管理
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>
      <Layout>
        <Header style={{ background: '#fff', padding: '0 24px', fontSize: 16 }}>
          管理后台 — {user?.username}
        </Header>
        <Content style={{ padding: 24, background: '#f5f5f5' }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
}
