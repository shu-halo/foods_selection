import { useState } from 'react';
import { Form, Input, Button, message, Typography, Divider } from 'antd';
import { MailOutlined } from '@ant-design/icons';
import { Link } from 'react-router-dom';
import apiClient from '@/api/client';

const { Title } = Typography;

export default function ForgotPassword() {
  const [loading, setLoading] = useState(false);
  const [sent, setSent] = useState(false);

  const onFinish = async (values: { email: string }) => {
    setLoading(true);
    try {
      await apiClient.post('/auth/forgot-password', values);
      setSent(true);
      message.success('重置密码邮件已发送');
    } catch {
      message.error('发送失败，请重试');
    } finally {
      setLoading(false);
    }
  };

  if (sent) {
    return (
      <div style={{ textAlign: 'center' }}>
        <Title level={3}>邮件已发送</Title>
        <p>请检查您的邮箱，按照邮件中的指引重置密码。</p>
        <Link to="/login">返回登录</Link>
      </div>
    );
  }

  return (
    <>
      <Title level={3} style={{ textAlign: 'center', marginBottom: 24 }}>忘记密码</Title>
      <Form onFinish={onFinish} size="large">
        <Form.Item name="email" rules={[{ required: true, type: 'email', message: '请输入有效邮箱' }]}>
          <Input prefix={<MailOutlined />} placeholder="注册邮箱" />
        </Form.Item>
        <Form.Item>
          <Button type="primary" htmlType="submit" loading={loading} block>发送重置邮件</Button>
        </Form.Item>
      </Form>
      <Divider />
      <div style={{ textAlign: 'center' }}>
        <Link to="/login">返回登录</Link>
      </div>
    </>
  );
}
