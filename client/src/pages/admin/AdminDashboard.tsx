import { useEffect } from 'react';
import { Typography, Card, Row, Col, Statistic, Table, Button, Space, Tag, Spin } from 'antd';
import { UserOutlined, UnorderedListOutlined, MedicineBoxOutlined, ApartmentOutlined } from '@ant-design/icons';
import { useAdminStore } from '@/store/adminStore';

const { Title } = Typography;

export default function AdminDashboard() {
  const {
    stats, recipes, herbs, isLoading,
    fetchStats, fetchRecipes, fetchHerbs, fetchIngredients,
    deleteRecipe, deleteHerb,
  } = useAdminStore();

  useEffect(() => {
    fetchStats();
    fetchRecipes();
    fetchHerbs();
    fetchIngredients();
  }, []);

  return (
    <div>
      <Title level={2}>管理概览</Title>
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} md={6}>
          <Card><Statistic title="用户总数" value={stats?.user_count || 0} prefix={<UserOutlined />} /></Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card><Statistic title="药膳数量" value={stats?.recipe_count || 0} prefix={<UnorderedListOutlined />} /></Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card><Statistic title="药材数量" value={stats?.herb_count || 0} prefix={<MedicineBoxOutlined />} /></Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card><Statistic title="证型规则" value={stats?.rule_count || 0} prefix={<ApartmentOutlined />} /></Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} md={12}>
          <Card title="药膳管理" extra={<Button type="link" onClick={fetchRecipes}>刷新</Button>}>
            {isLoading ? <Spin /> : (
              <Table
                dataSource={recipes.map((r: any) => ({ ...r, key: r.id }))}
                columns={[
                  { title: '名称', dataIndex: 'name' },
                  { title: '热量', dataIndex: 'calories', render: (v: number) => `${v} kcal` },
                  { title: '状态', dataIndex: 'is_published', render: (v: boolean) => <Tag color={v ? 'green' : 'orange'}>{v ? '已发布' : '草稿'}</Tag> },
                  { title: '操作', render: (_: any, r: any) => (
                    <Button size="small" danger onClick={() => deleteRecipe(r.id)}>删除</Button>
                  )},
                ]}
                pagination={false}
                size="small"
              />
            )}
          </Card>
        </Col>
        <Col xs={24} md={12}>
          <Card title="药材管理" extra={<Button type="link" onClick={fetchHerbs}>刷新</Button>}>
            <Table
              dataSource={herbs.map((h: any) => ({ ...h, key: h.id }))}
              columns={[
                { title: '名称', dataIndex: 'name' },
                { title: '性味', dataIndex: 'nature', render: (v: string, r: any) => `${v}${r.flavor}` },
                { title: '日用量上限', dataIndex: 'max_daily_g', render: (v: number) => `${v}g` },
                { title: '操作', render: (_: any, r: any) => (
                  <Button size="small" danger onClick={() => deleteHerb(r.id)}>删除</Button>
                )},
              ]}
              pagination={false}
              size="small"
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
