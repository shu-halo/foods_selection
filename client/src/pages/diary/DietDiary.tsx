import { useEffect } from 'react';
import { Typography, Card, Table, Tag, Button, Space, Progress, Alert, Spin, Modal, InputNumber, Select, message } from 'antd';
import { PlusOutlined } from '@ant-design/icons';
import { useDiaryStore } from '@/store/diaryStore';
import { useRecipeStore } from '@/store/recipeStore';
import { useState } from 'react';
import type { ColumnsType } from 'antd/es/table';

const { Title } = Typography;

interface DietRecordRow {
  id: string;
  time: string;
  recipe_name: string;
  servings: number;
  calories: number;
  meal_type: string;
}

export default function DietDiary() {
  const { records, dailySummary, alerts, fetchRecords, fetchSummary, fetchAlerts, createRecord, isLoading } = useDiaryStore();
  const { recipes, fetchRecipes } = useRecipeStore();
  const [modalOpen, setModalOpen] = useState(false);
  const [selectedRecipe, setSelectedRecipe] = useState<string>('');
  const [servings, setServings] = useState(1);
  const [mealType, setMealType] = useState('午餐');

  useEffect(() => {
    fetchRecords();
    fetchSummary();
    fetchAlerts();
    fetchRecipes();
  }, []);

  const handleAddRecord = async () => {
    if (!selectedRecipe) {
      message.warning('请选择药膳');
      return;
    }
    await createRecord({
      recipe_id: selectedRecipe,
      servings,
      meal_type: mealType,
    });
    setModalOpen(false);
    fetchSummary();
    fetchAlerts();
    message.success('饮食记录已添加');
  };

  const columns: ColumnsType<DietRecordRow> = [
    { title: '时间', dataIndex: 'time', key: 'time' },
    { title: '药膳名称', dataIndex: 'recipe_name', key: 'recipe_name' },
    { title: '份数', dataIndex: 'servings', key: 'servings' },
    { title: '热量', dataIndex: 'calories', key: 'calories', render: (v) => `${v || 0} kcal` },
    { title: '餐次', dataIndex: 'meal_type', key: 'meal_type', render: (v: string) => <Tag>{v}</Tag> },
  ];

  const dataSource: DietRecordRow[] = records.map((r: any) => ({
    id: r.id,
    time: r.recorded_at ? new Date(r.recorded_at).toLocaleString('zh-CN') : '',
    recipe_name: r.recipe_name || '未知药膳',
    servings: r.servings,
    calories: (r.recipe_calories || 0) * (r.servings || 1),
    meal_type: r.meal_type,
  }));

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Title level={2}>饮食日记</Title>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>记录饮食</Button>
      </div>

      {dailySummary && (
        <Card style={{ marginBottom: 16 }}>
          <Title level={4}>今日概览（{dailySummary.date}）</Title>
          <Space size="large" wrap>
            <div>总热量：<b>{dailySummary.total_calories}</b> kcal</div>
            <Progress percent={Math.min(100, (dailySummary.total_calories / 2000) * 100)} size="small" style={{ width: 200 }} />
            <div>蛋白质：<b>{dailySummary.total_protein}g</b></div>
            <div>脂肪：<b>{dailySummary.total_fat}g</b></div>
            <div>碳水：<b>{dailySummary.total_carbs}g</b></div>
          </Space>
        </Card>
      )}

      {alerts.length > 0 && (
        <Alert
          message="药材日摄入量监控"
          description={alerts.map((a: any) => a.message).join(' | ')}
          type="warning"
          showIcon
          style={{ marginBottom: 16 }}
        />
      )}

      <Card>
        {isLoading ? (
          <div style={{ textAlign: 'center', padding: 24 }}><Spin /></div>
        ) : (
          <Table columns={columns} dataSource={dataSource} pagination={false} rowKey="id" />
        )}
      </Card>

      <Modal
        title="记录饮食"
        open={modalOpen}
        onOk={handleAddRecord}
        onCancel={() => setModalOpen(false)}
        okText="保存"
        cancelText="取消"
      >
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div>
            <span>选择药膳：</span>
            <Select
              style={{ width: '100%', marginTop: 4 }}
              placeholder="搜索选择药膳"
              showSearch
              value={selectedRecipe}
              onChange={setSelectedRecipe}
              filterOption={(input, option: any) =>
                option?.children?.toLowerCase().includes(input.toLowerCase())
              }
              options={recipes.map((r: any) => ({ value: r.id, label: r.name, children: r.name }))}
            />
          </div>
          <div>
            <span>食用份量：</span>
            <InputNumber min={0.5} max={10} step={0.5} value={servings} onChange={(v) => setServings(v || 1)} style={{ width: '100%', marginTop: 4 }} />
          </div>
          <div>
            <span>餐次：</span>
            <Select
              style={{ width: '100%', marginTop: 4 }}
              value={mealType}
              onChange={setMealType}
              options={[
                { value: '早餐', label: '早餐' }, { value: '午餐', label: '午餐' },
                { value: '晚餐', label: '晚餐' }, { value: '加餐', label: '加餐' },
              ]}
            />
          </div>
        </Space>
      </Modal>
    </div>
  );
}
