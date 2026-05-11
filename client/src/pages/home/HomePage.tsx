import { useEffect } from 'react';
import { Typography, Card, Row, Col, Button, Spin } from 'antd';
import { ExperimentOutlined, StarOutlined, BookOutlined, BulbOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useHealthStore } from '@/store/healthStore';

const { Title, Paragraph } = Typography;

export default function HomePage() {
  const navigate = useNavigate();
  const { dailyQuote, fetchDailyQuote } = useHealthStore();

  useEffect(() => {
    fetchDailyQuote();
  }, []);

  const features = [
    { icon: <ExperimentOutlined />, title: '症状自辨', desc: 'AI辅助中医辨证，准确评估体质证型', path: '/diagnosis' },
    { icon: <StarOutlined />, title: '智能推荐', desc: '个性化药膳方案，辨证施膳调理', path: '/recommendations' },
    { icon: <BookOutlined />, title: '饮食日记', desc: '记录每日饮食，监控营养摄入', path: '/diary' },
    { icon: <BulbOutlined />, title: '药膳百科', desc: '浏览50+精选药膳，了解食材功效', path: '/recipes' },
  ];

  return (
    <div>
      <Card style={{ background: 'linear-gradient(135deg, #52c41a 0%, #73d13d 100%)', marginBottom: 24, borderRadius: 12 }}>
        <Title level={1} style={{ color: '#fff', marginBottom: 8 }}>
          🌿 药膳食养智能平台
        </Title>
        <Paragraph style={{ color: 'rgba(255,255,255,0.9)', fontSize: 16 }}>
          基于中医辨证施膳理论，为您提供个性化的药膳调理方案。
          通过症状自辨、体质评估，智能推荐最适合您的药膳食疗方。
        </Paragraph>
      </Card>

      <Title level={3} style={{ marginBottom: 16 }}>调理入口</Title>
      <Row gutter={[16, 16]}>
        {[
          { title: '失眠调理', desc: '睡眠困难、多梦易醒', icon: '😴' },
          { title: '脾胃调理', desc: '食欲不振、消化不良', icon: '🍽️' },
          { title: '气血调养', desc: '面色萎黄、神疲乏力', icon: '💪' },
          { title: '体质辨识', desc: '九种体质自测问卷', icon: '📋' },
        ].map((item) => (
          <Col xs={12} sm={12} md={6} key={item.title}>
            <Card hoverable onClick={() => navigate('/diagnosis')} style={{ textAlign: 'center', borderRadius: 8 }}>
              <div style={{ fontSize: 40, marginBottom: 8 }}>{item.icon}</div>
              <Title level={5}>{item.title}</Title>
              <Paragraph type="secondary">{item.desc}</Paragraph>
            </Card>
          </Col>
        ))}
      </Row>

      <Card style={{ marginTop: 24, textAlign: 'center', borderRadius: 8, background: '#fffbe6' }}>
        <Title level={4} style={{ color: '#ad8b00' }}>📜 每日养生签</Title>
        {dailyQuote ? (
          <>
            <Paragraph style={{ fontSize: 16, fontStyle: 'italic', color: '#666' }}>
              "{dailyQuote.quote_text}"
            </Paragraph>
            <Paragraph type="secondary" style={{ fontSize: 12 }}>
              —— {dailyQuote.source || '中医经典'}
            </Paragraph>
          </>
        ) : (
          <Spin />
        )}
      </Card>

      <Title level={3} style={{ marginTop: 32, marginBottom: 16 }}>平台功能</Title>
      <Row gutter={[16, 16]}>
        {features.map((f) => (
          <Col xs={24} sm={12} md={6} key={f.title}>
            <Card hoverable onClick={() => navigate(f.path)} style={{ borderRadius: 8 }}>
              <div style={{ fontSize: 32, color: '#52c41a', marginBottom: 8 }}>{f.icon}</div>
              <Title level={5}>{f.title}</Title>
              <Paragraph type="secondary">{f.desc}</Paragraph>
            </Card>
          </Col>
        ))}
      </Row>
    </div>
  );
}
