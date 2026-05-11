import { useEffect } from 'react';
import { Typography, Card, Descriptions, Progress, Button, Alert, Space, Spin, Empty } from 'antd';
import { useNavigate } from 'react-router-dom';
import { useDiagnosisStore } from '@/store/diagnosisStore';

const { Title } = Typography;

export default function DiagnosisResult() {
  const navigate = useNavigate();
  const { result, reset } = useDiagnosisStore();

  useEffect(() => {
    return () => { reset(); };
  }, []);

  if (!result) {
    return (
      <div style={{ textAlign: 'center', padding: 48 }}>
        <Empty description="暂无辨证结果" />
        <Button type="primary" onClick={() => navigate('/diagnosis')} style={{ marginTop: 16 }}>
          去进行辨证
        </Button>
      </div>
    );
  }

  const {
    syndrome_type: syndrome,
    score,
    max_score: maxScore,
    confidence,
    matched_rules: matchedRules,
    explanation,
  } = result as any;

  return (
    <div>
      <Title level={2}>辨证结果</Title>
      <Card style={{ marginBottom: 24 }}>
        <Title level={3} style={{ color: '#52c41a' }}>
          {syndrome?.name || '未知证型'}
        </Title>
        <Descriptions column={2} bordered style={{ marginBottom: 16 }}>
          <Descriptions.Item label="证型得分">
            {score} / {maxScore}
          </Descriptions.Item>
          <Descriptions.Item label="置信度">
            <Progress percent={Math.round((confidence || 0) * 100)} size="small" style={{ width: 200 }} />
          </Descriptions.Item>
          <Descriptions.Item label="命中规则数" span={2}>
            {matchedRules?.length || 0} 条
          </Descriptions.Item>
        </Descriptions>

        {explanation && (
          <Alert
            type="success"
            message="辨证分析说明"
            description={explanation}
            showIcon
          />
        )}

        {syndrome?.care_recommendations && (
          <Alert
            type="info"
            message="调理建议"
            description={syndrome.care_recommendations}
            showIcon
            style={{ marginTop: 12 }}
          />
        )}

        <Space style={{ marginTop: 24 }}>
          <Button type="primary" size="large" onClick={() => navigate('/recommendations')}>
            查看推荐药膳
          </Button>
          <Button size="large" onClick={() => navigate('/diagnosis')}>
            重新评估
          </Button>
        </Space>
      </Card>
    </div>
  );
}
