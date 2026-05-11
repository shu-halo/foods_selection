import { useEffect } from 'react';
import { Typography, Card, Row, Col, Steps, Button, Spin } from 'antd';
import { useNavigate } from 'react-router-dom';
import { useDiagnosisStore } from '@/store/diagnosisStore';

const { Title, Paragraph } = Typography;

const iconMap: Record<string, string> = {
  '睡眠': '😴', '脾胃': '🍽️', '气血': '😰', '情志': '💭', '疼痛': '🤕',
};

export default function DiagnosisHub() {
  const navigate = useNavigate();
  const { symptoms, loadSymptoms, startDiagnosis } = useDiagnosisStore();

  useEffect(() => {
    loadSymptoms();
  }, []);

  const handleStart = async (symptomId: string) => {
    await startDiagnosis(symptomId);
    navigate(`/diagnosis/${symptomId}/questionnaire`);
  };

  return (
    <div>
      <Title level={2}>症状自辨</Title>
      <Paragraph type="secondary">
        选择您当前的主诉症状，系统将通过动态问卷和中医规则引擎为您进行证型推断。
      </Paragraph>

      <Title level={4} style={{ marginTop: 24 }}>可辨证症状</Title>
      <Row gutter={[16, 16]}>
        {symptoms.length === 0 ? (
          <Col span={24} style={{ textAlign: 'center', padding: 48 }}>
            <Spin size="large" />
          </Col>
        ) : (
          symptoms.map((s) => (
            <Col xs={24} sm={12} md={8} key={s.id}>
              <Card hoverable onClick={() => handleStart(s.id)}>
                <div style={{ fontSize: 40, textAlign: 'center' }}>
                  {iconMap[s.category] || '📋'}
                </div>
                <Title level={5} style={{ textAlign: 'center' }}>{s.name}辨证</Title>
                <Paragraph type="secondary" style={{ textAlign: 'center' }}>
                  {s.description}
                </Paragraph>
                <Button type="primary" block>开始评估</Button>
              </Card>
            </Col>
          ))
        )}
      </Row>

      <Card style={{ marginTop: 32 }}>
        <Title level={4}>辨证流程</Title>
        <Steps
          current={-1}
          items={[
            { title: '选择症状', description: '选择您当前的主诉症状' },
            { title: '动态问卷', description: '回答一系列中医辨证问题' },
            { title: '证型推断', description: '系统根据规则引擎推断证型' },
            { title: '获得推荐', description: '基于证型获取个性化药膳推荐' },
          ]}
        />
      </Card>
    </div>
  );
}
