import { useEffect } from 'react';
import { Typography, Card, Row, Col, Tag, Input, Select, Space, Spin } from 'antd';
import { SearchOutlined, FireOutlined, ClockCircleOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useRecipeStore } from '@/store/recipeStore';

const { Title, Paragraph } = Typography;

export default function RecipeList() {
  const navigate = useNavigate();
  const { recipes, filters, isLoading, fetchRecipes, setFilters } = useRecipeStore();

  useEffect(() => {
    fetchRecipes();
  }, []);

  return (
    <div>
      <Title level={2}>药膳浏览</Title>
      <Card style={{ marginBottom: 16 }}>
        <Space wrap>
          <Input.Search
            placeholder="搜索药膳名称..."
            style={{ width: 300 }}
            prefix={<SearchOutlined />}
            onSearch={(v) => setFilters({ search: v || undefined })}
            allowClear
          />
          <Select
            placeholder="适用证型"
            style={{ width: 160 }}
            allowClear
            onChange={(v) => setFilters({ syndrome: v })}
            options={[
              { value: '心脾两虚证', label: '心脾两虚' },
              { value: '阴虚火旺证', label: '阴虚火旺' },
              { value: '肝火扰心证', label: '肝火扰心' },
              { value: '脾胃气虚证', label: '脾胃气虚' },
              { value: '气血两虚证', label: '气血两虚' },
            ]}
          />
          <Select
            placeholder="季节"
            style={{ width: 120 }}
            allowClear
            onChange={(v) => setFilters({ season: v })}
            options={[
              { value: '春', label: '春' }, { value: '夏', label: '夏' },
              { value: '秋', label: '秋' }, { value: '冬', label: '冬' },
              { value: '通用', label: '通用' },
            ]}
          />
          <Select
            placeholder="难度"
            style={{ width: 120 }}
            allowClear
            onChange={(v) => setFilters({ difficulty: v })}
            options={[
              { value: '简单', label: '简单' }, { value: '中等', label: '中等' }, { value: '困难', label: '困难' },
            ]}
          />
          <Select
            placeholder="餐次"
            style={{ width: 120 }}
            allowClear
            onChange={(v) => setFilters({ meal_type: v })}
            options={[
              { value: '早餐', label: '早餐' }, { value: '午餐', label: '午餐' },
              { value: '晚餐', label: '晚餐' }, { value: '加餐', label: '加餐' },
              { value: '饮品', label: '饮品' },
            ]}
          />
        </Space>
      </Card>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: 48 }}><Spin size="large" /></div>
      ) : (
        <Row gutter={[16, 16]}>
          {recipes.map((recipe) => (
            <Col xs={24} sm={12} md={8} key={recipe.id}>
              <Card hoverable onClick={() => navigate(`/recipes/${recipe.id}`)}>
                <Title level={5}>{recipe.name}</Title>
                <Paragraph type="secondary" ellipsis={{ rows: 2 }}>{recipe.description}</Paragraph>
                <Space>
                  <Tag color="green">{recipe.season}</Tag>
                  <Tag color="orange">{recipe.difficulty}</Tag>
                  <Tag color="blue">{recipe.meal_type}</Tag>
                </Space>
                <div style={{ marginTop: 8, color: '#999' }}>
                  <FireOutlined /> {recipe.calories} kcal &nbsp;
                  <ClockCircleOutlined /> {recipe.cooking_time}分钟
                </div>
              </Card>
            </Col>
          ))}
          {recipes.length === 0 && (
            <Col span={24} style={{ textAlign: 'center', padding: 48, color: '#999' }}>
              暂无药膳数据
            </Col>
          )}
        </Row>
      )}
    </div>
  );
}
