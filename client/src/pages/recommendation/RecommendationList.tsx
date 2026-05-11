import { useEffect } from 'react';
import { Typography, Card, Row, Col, Tag, Switch, Space, Button, Progress, Spin, Empty } from 'antd';
import { FireOutlined, ClockCircleOutlined, StarOutlined, WarningOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { useAuthStore } from '@/store/authStore';

const { Title, Paragraph } = Typography;

export default function RecommendationList() {
  const navigate = useNavigate();
  const { isAuthenticated } = useAuthStore();
  const { results, isLoading, calorieControl, fetchRecommendations, setCalorieControl } = useRecommendationStore();

  useEffect(() => {
    if (isAuthenticated) {
      fetchRecommendations();
    }
  }, [isAuthenticated]);

  if (!isAuthenticated) {
    return (
      <div style={{ textAlign: 'center', padding: 48 }}>
        <Empty description="请先登录以获取个性化推荐" />
        <Button type="primary" onClick={() => navigate('/login')} style={{ marginTop: 16 }}>
          去登录
        </Button>
      </div>
    );
  }

  return (
    <div>
      <Title level={2}>个性化推荐</Title>
      <Card style={{ marginBottom: 16 }}>
        <Space>
          <span>热量控制：<Switch checked={calorieControl} onChange={setCalorieControl} /></span>
          {calorieControl && <Tag color="orange">单餐不超过日目标40%</Tag>}
          <Button type="primary" onClick={fetchRecommendations} loading={isLoading}>
            刷新推荐
          </Button>
        </Space>
      </Card>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: 48 }}><Spin size="large" /></div>
      ) : results.length === 0 ? (
        <Empty description="暂无推荐，请先完成症状辨证" />
      ) : (
        <Row gutter={[16, 16]}>
          {results.map((item: any, idx: number) => (
            <Col xs={24} sm={12} md={8} key={item.recipe_id || idx}>
              <Card hoverable onClick={() => navigate(`/recipes/${item.recipe_id}`)}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Title level={5}>{item.recipe_name}</Title>
                  <Tag color="gold"><StarOutlined /> {item.score}分</Tag>
                </div>
                <Progress
                  percent={Math.min(100, item.score)}
                  size="small"
                  strokeColor="#52c41a"
                  style={{ marginBottom: 8 }}
                />
                {item.score_breakdown && (
                  <Paragraph type="secondary" style={{ fontSize: 12 }}>
                    证型 {item.score_breakdown.syndrome_match}% | 体质 {item.score_breakdown.constitution_fit}% | 季节 {item.score_breakdown.season_fit}% | 偏好 {item.score_breakdown.preference_match}% | 热度 {item.score_breakdown.popularity_norm}%
                  </Paragraph>
                )}
                {item.recipe && (
                  <Space>
                    <FireOutlined /> {item.recipe.calories} kcal
                    <ClockCircleOutlined /> {item.recipe.cooking_time}分钟
                  </Space>
                )}
                {item.warnings && item.warnings.length > 0 && (
                  <div style={{ marginTop: 8 }}>
                    {item.warnings.slice(0, 2).map((w: string, i: number) => (
                      <Tag key={i} color="warning" icon={<WarningOutlined />}>{w}</Tag>
                    ))}
                  </div>
                )}
              </Card>
            </Col>
          ))}
        </Row>
      )}
    </div>
  );
}
