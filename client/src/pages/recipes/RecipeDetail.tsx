import { useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Typography, Card, Descriptions, Tag, Steps, Button, Space, Divider, Alert, Spin, message } from 'antd';
import { FireOutlined, ClockCircleOutlined, WarningOutlined, HeartOutlined, HeartFilled } from '@ant-design/icons';
import { useRecipeStore } from '@/store/recipeStore';
import { useDiaryStore } from '@/store/diaryStore';
import { useProfileStore } from '@/store/profileStore';

const { Title } = Typography;

export default function RecipeDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { currentRecipe: recipe, isLoading, fetchRecipe } = useRecipeStore();
  const { createRecord } = useDiaryStore();
  const { favorites, fetchFavorites, addFavorite, deleteFavorite } = useProfileStore();

  useEffect(() => {
    if (id) {
      fetchRecipe(id);
      fetchFavorites();
    }
  }, [id]);

  const isFavorited = favorites.some((f: any) => f.id === id);

  const handleMarkEaten = async () => {
    if (!recipe) return;
    await createRecord({
      recipe_id: recipe.id,
      servings: 1,
      meal_type: recipe.meal_type,
    });
    message.success(`已记录：${recipe.name}`);
  };

  const handleToggleFavorite = async () => {
    if (!id) return;
    if (isFavorited) {
      await deleteFavorite(id);
      message.success('已取消收藏');
    } else {
      await addFavorite(id);
      message.success('已收藏');
    }
  };

  if (isLoading || !recipe) {
    return <div style={{ textAlign: 'center', padding: 48 }}><Spin size="large" /></div>;
  }

  const steps = (recipe as any).steps || [];
  const ingredients = (recipe as any).recipe_ingredients || (recipe as any).ingredients || [];
  const herbs = (recipe as any).recipe_herbs || (recipe as any).herbs || [];

  return (
    <div>
      <Title level={2}>{recipe.name}</Title>
      <Card>
        <Descriptions column={3} bordered size="small">
          <Descriptions.Item label="热量"><FireOutlined /> {recipe.calories} kcal</Descriptions.Item>
          <Descriptions.Item label="烹饪时间"><ClockCircleOutlined /> {recipe.cooking_time} 分钟</Descriptions.Item>
          <Descriptions.Item label="难度">{recipe.difficulty}</Descriptions.Item>
          <Descriptions.Item label="季节">{recipe.season}</Descriptions.Item>
          <Descriptions.Item label="餐次">{recipe.meal_type}</Descriptions.Item>
          <Descriptions.Item label="食用份量">1-2人份</Descriptions.Item>
        </Descriptions>

        <Divider />

        <Title level={4}>食材</Title>
        <Space wrap>
          {ingredients.map((ri: any, idx: number) => (
            <Tag key={idx}>
              {ri.ingredient?.name || ri.name || ''} {(ri.amount_g || ri.amount)}g
            </Tag>
          ))}
          {ingredients.length === 0 && <span style={{ color: '#999' }}>暂无食材数据</span>}
        </Space>

        <Title level={4} style={{ marginTop: 16 }}>药材</Title>
        <Space wrap>
          {herbs.map((rh: any, idx: number) => (
            <Tag key={idx} color="green">
              {rh.herb?.name || rh.name || ''} — {rh.herb?.nature || ''},{rh.herb?.flavor || ''} {(rh.amount_g || rh.amount)}g
            </Tag>
          ))}
          {herbs.length === 0 && <span style={{ color: '#999' }}>暂无药材数据</span>}
        </Space>

        {recipe.contraindications && (recipe.contraindications as any).length > 0 && (
          <Alert
            style={{ marginTop: 16 }}
            type="warning"
            icon={<WarningOutlined />}
            message="禁忌注意"
            description={(recipe.contraindications as string[]).join('；')}
            showIcon
          />
        )}

        <Divider />

        <Title level={4}>功效</Title>
        <Space wrap>
          {(recipe.efficacy as string[] || []).map((e: string, i: number) => (
            <Tag key={i} color="blue">{e}</Tag>
          ))}
        </Space>

        <Title level={4} style={{ marginTop: 16 }}>适用证型</Title>
        <Space wrap>
          {(recipe.suitable_syndromes as string[] || []).map((s: string, i: number) => (
            <Tag key={i} color="purple">{s}</Tag>
          ))}
        </Space>

        <Divider />

        <Title level={4}>做法步骤</Title>
        {steps.length > 0 ? (
          <Steps
            direction="vertical"
            items={steps.map((s: any) => ({
              title: s.description || `步骤 ${s.step}`,
              description: s.duration ? `约${s.duration}分钟` : '',
            }))}
          />
        ) : (
          <Paragraph type="secondary">{recipe.description}</Paragraph>
        )}

        <Divider />

        <Space>
          <Button type="primary" size="large" onClick={handleMarkEaten}>标记已食</Button>
          <Button
            size="large"
            icon={isFavorited ? <HeartFilled /> : <HeartOutlined />}
            onClick={handleToggleFavorite}
          >
            {isFavorited ? '已收藏' : '收藏'}
          </Button>
          <Button size="large" onClick={() => navigate('/recommendations')}>
            获取更多推荐
          </Button>
        </Space>
      </Card>
    </div>
  );
}

const { Paragraph } = Typography;
