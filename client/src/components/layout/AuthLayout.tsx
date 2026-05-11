import { Outlet, Link } from 'react-router-dom';
import { Layout, Row, Col } from 'antd';

export default function AuthLayout() {
  return (
    <Layout style={{ minHeight: '100vh', background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)' }}>
      <Row justify="center" align="middle" style={{ minHeight: '100vh' }}>
        <Col xs={22} sm={16} md={12} lg={8} xl={6}>
          <div style={{ textAlign: 'center', marginBottom: 32 }}>
            <Link to="/" style={{ fontSize: 28, fontWeight: 'bold', color: '#52c41a', textDecoration: 'none' }}>
              🌿 药膳食养
            </Link>
          </div>
          <div style={{ background: '#fff', padding: '32px 24px', borderRadius: 8, boxShadow: '0 4px 16px rgba(0,0,0,0.1)' }}>
            <Outlet />
          </div>
        </Col>
      </Row>
    </Layout>
  );
}
