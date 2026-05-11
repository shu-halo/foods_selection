import { useEffect } from 'react';
import { Typography, Card, Row, Col, Statistic, Progress, Table, Tag, Spin } from 'antd';
import { FireOutlined, ThunderboltOutlined, DashboardOutlined, WarningOutlined } from '@ant-design/icons';
import ReactEChartsCore from 'echarts-for-react';
import { useHealthStore } from '@/store/healthStore';

const { Title } = Typography;

export default function HealthDashboard() {
  const { dashboard, isLoading, fetchDashboard } = useHealthStore();

  useEffect(() => {
    fetchDashboard();
  }, []);

  if (isLoading || !dashboard) {
    return <div style={{ textAlign: 'center', padding: 48 }}><Spin size="large" /></div>;
  }

  const nutritionOption = {
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: dashboard.nutrition_data.length > 0
        ? dashboard.nutrition_data.map((d: any) => ({ value: d.value, name: d.name }))
        : [{ value: 1, name: '暂无数据' }],
    }],
  };

  const herbOption = {
    xAxis: { type: 'category', data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'] },
    yAxis: { type: 'value', name: '克(g)' },
    series: [{ data: dashboard.herb_trend, type: 'line', smooth: true, areaStyle: {} }],
  };

  return (
    <div>
      <Title level={2}>健康看板</Title>
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} md={6}>
          <Card><Statistic title="本周药膳食用" value={dashboard.weekly_recipe_count} suffix="次" prefix={<FireOutlined />} /></Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card><Statistic title="日均热量摄入" value={dashboard.avg_daily_calories} suffix="kcal" prefix={<ThunderboltOutlined />} /></Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card><Statistic title="体质评分变化" value={dashboard.constitution_score || '--'} suffix="/100" prefix={<DashboardOutlined />} /></Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card><Statistic
            title="安全预警" value={dashboard.alert_count} suffix="条"
            prefix={<WarningOutlined />}
            valueStyle={{ color: dashboard.alert_count > 0 ? '#ff4d4f' : '#52c41a' }}
          /></Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} md={12}>
          <Card title="营养结构"><ReactEChartsCore option={nutritionOption} /></Card>
        </Col>
        <Col xs={24} md={12}>
          <Card title="药材日摄入趋势（近7天 g）"><ReactEChartsCore option={herbOption} /></Card>
        </Col>
      </Row>

      <Card title="证型评估历史" style={{ marginTop: 16 }}>
        <Table
          dataSource={dashboard.diagnosis_history.map((d: any, i: number) => ({
            key: String(i), ...d,
          }))}
          columns={[
            { title: '日期', dataIndex: 'date', render: (v: string) => v?.slice(0, 10) || '' },
            { title: '证型', dataIndex: 'syndrome', render: (v: string) => <Tag color="purple">{v?.slice(0, 20) || '--'}</Tag> },
            { title: '置信度', dataIndex: 'confidence', render: (v: number) => <Progress percent={v || 0} size="small" /> },
          ]}
          pagination={false}
        />
      </Card>
    </div>
  );
}
