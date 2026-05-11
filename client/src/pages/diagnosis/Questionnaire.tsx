import { useEffect, useState } from 'react';
import { Typography, Card, Radio, Checkbox, Slider, Button, Space, Progress, Spin, message } from 'antd';
import { useParams, useNavigate } from 'react-router-dom';
import { useDiagnosisStore } from '@/store/diagnosisStore';

const { Title } = Typography;

export default function Questionnaire() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const {
    questions, currentQuestionIndex,
    loadSymptoms, startDiagnosis, answerQuestion, submitDiagnosis, result,
  } = useDiagnosisStore();

  const [answers, setAnswers] = useState<Record<string, string | string[]>>({});
  const [idx, setIdx] = useState(0);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (id) {
      loadSymptoms().then(() => {
        startDiagnosis(id);
      });
    }
  }, [id]);

  const currentQuestion = questions[idx];
  const progress = questions.length > 0 ? Math.round(((idx) / questions.length) * 100) : 0;

  const getCurrentAnswer = () => {
    if (!currentQuestion) return undefined;
    return answers[currentQuestion.id];
  };

  const handleAnswer = (value: string | string[]) => {
    if (!currentQuestion) return;
    setAnswers((prev) => ({ ...prev, [currentQuestion.id]: value }));
  };

  const handleNext = () => {
    if (!currentQuestion) return;
    const answer = answers[currentQuestion.id];
    if (answer === undefined) {
      message.warning('请先选择您的答案');
      return;
    }
    answerQuestion(currentQuestion.id, answer);
    if (idx < questions.length - 1) {
      setIdx(idx + 1);
    } else {
      handleSubmit();
    }
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    try {
      await submitDiagnosis();
      navigate(`/diagnosis/${id}/result`);
    } catch {
      message.error('评估提交失败');
    } finally {
      setSubmitting(false);
    }
  };

  if (questions.length === 0) {
    return (
      <div style={{ textAlign: 'center', padding: 48 }}>
        <Spin size="large" />
        <p>加载问卷中...</p>
      </div>
    );
  }

  return (
    <div>
      <Title level={2}>症状辨证问卷</Title>
      <Progress percent={progress} style={{ marginBottom: 24 }} />
      <Card>
        <Title level={4}>
          问题 {idx + 1}/{questions.length}：{currentQuestion?.question_text}
        </Title>

        {currentQuestion?.question_type === 'single' && (
          <Radio.Group
            style={{ width: '100%' }}
            value={getCurrentAnswer() as string}
            onChange={(e) => handleAnswer(e.target.value)}
          >
            <Space direction="vertical" style={{ width: '100%' }}>
              {(currentQuestion.options || []).map((opt: any) => (
                <Radio key={opt.value} value={opt.value} style={{ padding: '12px 0' }}>
                  {opt.text}
                </Radio>
              ))}
            </Space>
          </Radio.Group>
        )}

        {currentQuestion?.question_type === 'multiple' && (
          <Checkbox.Group
            style={{ width: '100%' }}
            value={getCurrentAnswer() as string[]}
            onChange={(vals) => handleAnswer(vals as string[])}
          >
            <Space direction="vertical" style={{ width: '100%' }}>
              {(currentQuestion.options || []).map((opt: any) => (
                <Checkbox key={opt.value} value={opt.value} style={{ padding: '12px 0' }}>
                  {opt.text}
                </Checkbox>
              ))}
            </Space>
          </Checkbox.Group>
        )}

        {currentQuestion?.question_type === 'scale' && (
          <div style={{ padding: '0 16px' }}>
            <Slider
              min={1}
              max={5}
              marks={{ 1: '没有', 2: '很少', 3: '有时', 4: '经常', 5: '总是' }}
              value={Number(getCurrentAnswer()) || 1}
              onChange={(v) => handleAnswer(String(v))}
            />
          </div>
        )}

        <div style={{ marginTop: 32, textAlign: 'right' }}>
          <Space>
            {idx > 0 && (
              <Button onClick={() => setIdx(idx - 1)}>上一题</Button>
            )}
            <Button type="primary" onClick={handleNext} loading={submitting}>
              {idx < questions.length - 1 ? '下一题' : '提交评估'}
            </Button>
          </Space>
        </div>
      </Card>
    </div>
  );
}
