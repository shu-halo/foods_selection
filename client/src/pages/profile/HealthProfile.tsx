import { useEffect, useState } from 'react';
import { Typography, Card, Descriptions, Button, Tabs, Form, Input, Select, InputNumber, DatePicker, message, Tag, Modal, Space, Popconfirm } from 'antd';
import { PlusOutlined, DeleteOutlined } from '@ant-design/icons';
import { useProfileStore } from '@/store/profileStore';
import dayjs from 'dayjs';

const { Title } = Typography;

export default function HealthProfile() {
  const {
    profile, diseases, preferences, constitutionAssessments,
    fetchProfile, updateProfile, fetchDiseases, addDisease, deleteDisease,
    fetchPreferences, updatePreferences, fetchConstitution,
  } = useProfileStore();

  const [editing, setEditing] = useState(false);
  const [form] = Form.useForm();
  const [diseaseModal, setDiseaseModal] = useState(false);
  const [diseaseForm] = Form.useForm();

  useEffect(() => {
    fetchProfile();
    fetchDiseases();
    fetchPreferences();
    fetchConstitution();
  }, []);

  const handleSaveProfile = async (values: any) => {
    if (values.birth_date) {
      values.birth_date = values.birth_date.format('YYYY-MM-DD');
    }
    await updateProfile(values);
    message.success('档案已更新');
    setEditing(false);
  };

  const handleAddDisease = async (values: any) => {
    await addDisease(values);
    message.success('病史已添加');
    setDiseaseModal(false);
    diseaseForm.resetFields();
  };

  return (
    <div>
      <Title level={2}>健康档案</Title>
      <Tabs
        items={[
          {
            key: 'basic',
            label: '基本信息',
            children: (
              <Card>
                {editing ? (
                  <Form form={form} layout="vertical" onFinish={handleSaveProfile} initialValues={{
                    ...profile,
                    birth_date: profile?.birth_date ? dayjs(profile.birth_date) : undefined,
                  }}>
                    <Form.Item label="性别" name="gender">
                      <Select options={[{ value: 'male', label: '男' }, { value: 'female', label: '女' }]} />
                    </Form.Item>
                    <Form.Item label="出生日期" name="birth_date">
                      <DatePicker />
                    </Form.Item>
                    <Form.Item label="身高 (cm)" name="height_cm">
                      <InputNumber style={{ width: '100%' }} min={50} max={250} />
                    </Form.Item>
                    <Form.Item label="体重 (kg)" name="weight_kg">
                      <InputNumber style={{ width: '100%' }} min={20} max={300} />
                    </Form.Item>
                    <Form.Item label="腰围 (cm)" name="waist_cm">
                      <InputNumber style={{ width: '100%' }} min={30} max={200} />
                    </Form.Item>
                    <Form.Item label="活动系数 (1-5)" name="activity_level">
                      <Select options={[
                        { value: 1, label: '1 - 久坐不动' }, { value: 2, label: '2 - 轻度活动' },
                        { value: 3, label: '3 - 中度活动' }, { value: 4, label: '4 - 高度活动' },
                        { value: 5, label: '5 - 极高活动' },
                      ]} />
                    </Form.Item>
                    <Form.Item label="日热量目标 (kcal)" name="daily_calorie_target">
                      <InputNumber style={{ width: '100%' }} min={500} max={5000} />
                    </Form.Item>
                    <Space>
                      <Button type="primary" htmlType="submit">保存</Button>
                      <Button onClick={() => setEditing(false)}>取消</Button>
                    </Space>
                  </Form>
                ) : (
                  <>
                    <Descriptions column={2} bordered>
                      <Descriptions.Item label="性别">{profile?.gender === 'male' ? '男' : profile?.gender === 'female' ? '女' : '未填写'}</Descriptions.Item>
                      <Descriptions.Item label="出生日期">{profile?.birth_date || '未填写'}</Descriptions.Item>
                      <Descriptions.Item label="身高">{profile?.height_cm ? `${profile.height_cm} cm` : '未填写'}</Descriptions.Item>
                      <Descriptions.Item label="体重">{profile?.weight_kg ? `${profile.weight_kg} kg` : '未填写'}</Descriptions.Item>
                      <Descriptions.Item label="腰围">{profile?.waist_cm ? `${profile.waist_cm} cm` : '未填写'}</Descriptions.Item>
                      <Descriptions.Item label="活动系数">{profile?.activity_level || '未填写'}</Descriptions.Item>
                    </Descriptions>
                    <Button type="primary" style={{ marginTop: 16 }} onClick={() => setEditing(true)}>编辑档案</Button>
                  </>
                )}
              </Card>
            ),
          },
          {
            key: 'diseases',
            label: '病史与过敏',
            children: (
              <Card>
                <Button type="dashed" icon={<PlusOutlined />} onClick={() => setDiseaseModal(true)} style={{ marginBottom: 16 }}>
                  添加病史
                </Button>
                {diseases.length === 0 ? (
                  <p style={{ color: '#999' }}>暂无病史记录</p>
                ) : (
                  diseases.map((d: any) => (
                    <Tag key={d.id} closable onClose={() => deleteDisease(d.id)} style={{ margin: 4, padding: '4px 8px' }}>
                      {d.disease_name} ({d.disease_type === 'chronic' ? '慢性' : '过敏'} / {d.severity})
                    </Tag>
                  ))
                )}

                <Modal
                  title="添加病史/过敏"
                  open={diseaseModal}
                  onCancel={() => setDiseaseModal(false)}
                  onOk={() => diseaseForm.submit()}
                >
                  <Form form={diseaseForm} layout="vertical" onFinish={handleAddDisease}>
                    <Form.Item label="名称" name="disease_name" rules={[{ required: true }]}>
                      <Input placeholder="如：高血压、花生过敏" />
                    </Form.Item>
                    <Form.Item label="类型" name="disease_type" rules={[{ required: true }]}>
                      <Select options={[
                        { value: 'chronic', label: '慢性病' }, { value: 'allergy', label: '过敏' },
                      ]} />
                    </Form.Item>
                    <Form.Item label="严重程度" name="severity" initialValue="low">
                      <Select options={[
                        { value: 'low', label: '轻度' }, { value: 'medium', label: '中度' }, { value: 'high', label: '重度' },
                      ]} />
                    </Form.Item>
                    <Form.Item label="备注" name="notes">
                      <Input.TextArea />
                    </Form.Item>
                  </Form>
                </Modal>
              </Card>
            ),
          },
          {
            key: 'preferences',
            label: '饮食偏好',
            children: (
              <Card>
                <p>口味偏好：{(preferences as any)?.tastes?.length ? (preferences as any).tastes.join('、') : '未设置'}</p>
                <p>菜系偏好：{(preferences as any)?.cuisines?.length ? (preferences as any).cuisines.join('、') : '未设置'}</p>
                <p>排除食材：{preferences?.excluded_ingredients?.length ? preferences.excluded_ingredients.join('、') : '无'}</p>
                <Button type="primary" style={{ marginTop: 8 }} onClick={async () => {
                  await updatePreferences({ taste: ['甘', '清淡'], cuisine: ['粤菜', '家常'] } as any);
                  message.success('偏好已更新（示例值）');
                }}>设置偏好（示例）</Button>
              </Card>
            ),
          },
          {
            key: 'constitution',
            label: '体质评估',
            children: (
              <Card>
                {constitutionAssessments.length === 0 ? (
                  <>
                    <p style={{ color: '#999' }}>暂未进行体质评估</p>
                    <Button type="primary">开始体质问卷</Button>
                  </>
                ) : (
                  constitutionAssessments.map((a: any) => (
                    <Card key={a.id} size="small" style={{ marginBottom: 8 }}>
                      <p><b>{a.type_name || '体质'}</b> — 得分：{a.score}</p>
                      <p style={{ color: '#999', fontSize: 12 }}>评估时间：{a.assessed_at}</p>
                    </Card>
                  ))
                )}
              </Card>
            ),
          },
        ]}
      />
    </div>
  );
}
