import { useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Typography, Card, Descriptions, Tag, Space, Button, Spin } from 'antd';
import { useDiaryStore } from '@/store/diaryStore';

const { Title } = Typography;

export default function DietRecordDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { currentRecord: record, isLoading, fetchRecord } = useDiaryStore();

  useEffect(() => {
    if (id) fetchRecord(id);
  }, [id]);

  if (isLoading) {
    return <div style={{ textAlign: 'center', padding: 48 }}><Spin size="large" /></div>;
  }

  if (!record) {
    return (
      <div style={{ textAlign: 'center', padding: 48 }}>
        <p>记录不存在</p>
        <Button onClick={() => navigate('/diary')}>返回日记</Button>
      </div>
    );
  }

  const r = record as any;

  return (
    <div>
      <Title level={2}>饮食记录详情</Title>
      <Card>
        <Descriptions column={2} bordered>
          <Descriptions.Item label="药膳名称">{r.recipe_name || '未知药膳'}</Descriptions.Item>
          <Descriptions.Item label="记录时间">
            {r.recorded_at ? new Date(r.recorded_at).toLocaleString('zh-CN') : ''}
          </Descriptions.Item>
          <Descriptions.Item label="食用份量">{r.servings} 份</Descriptions.Item>
          <Descriptions.Item label="餐次"><Tag color="blue">{r.meal_type}</Tag></Descriptions.Item>
          <Descriptions.Item label="热量摄入">
            {(r.recipe_calories || 0) * (r.servings || 1)} kcal
          </Descriptions.Item>
          <Descriptions.Item label="备注">{r.notes || '无'}</Descriptions.Item>
        </Descriptions>
        <Space style={{ marginTop: 16 }}>
          <Button onClick={() => navigate('/diary')}>返回日记</Button>
        </Space>
      </Card>
    </div>
  );
}
