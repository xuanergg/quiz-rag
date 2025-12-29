/**
 * 试卷结构化上传测试页面
 */

import React, { useState } from 'react';
import {
  Upload,
  Button,
  Form,
  Input,
  Select,
  Card,
  message,
  Tabs,
  Statistic,
  Row,
  Col,
  Alert,
  Spin,
  Divider,
  Tag,
  Space,
} from 'antd';
import {
  UploadOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  SyncOutlined,
  DownloadOutlined,
  SearchOutlined,
} from '@ant-design/icons';
import { UploadFile } from 'antd/es/upload/interface';
import ReactMarkdown from 'react-markdown';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import rehypeRaw from 'rehype-raw';
import 'katex/dist/katex.min.css';

import { uploadQuiz, getQuizResult, QuizResultResponse } from '../services/quizUpload';

const { TextArea } = Input;
const { TabPane } = Tabs;
const { Option } = Select;

const QuizUploadTest: React.FC = () => {
  const [form] = Form.useForm();
  const [queryForm] = Form.useForm();
  const [fileList, setFileList] = useState<UploadFile[]>([]);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [result, setResult] = useState<QuizResultResponse | null>(null);
  const [quizId, setQuizId] = useState<string>('');

  // 学科列表
  const subjects = ['物理', '数学', '化学', '生物', '语文', '英语', '历史', '地理', '政治'];

  // 处理文件上传
  const handleUpload = async (values: any) => {
    if (!selectedFile) {
      message.error('请选择要上传的DOCX文件');
      return;
    }

    setUploading(true);
    setResult(null);
    setQuizId('');

    try {
      // 上传文件
      const uploadResponse = await uploadQuiz(
        selectedFile,
        values.subject,
        values.examTitle || undefined
      );

      message.success(uploadResponse.message);
      setQuizId(uploadResponse.quiz_id);
      setUploading(false);

      // 不再自动轮询，由用户手动点击查询按钮
      message.info('上传成功！请点击"查询结果"按钮查看处理进度');

    } catch (error: any) {
      setUploading(false);
      console.error('上传失败:', error);
      message.error(`上传失败: ${error.response?.data?.detail || error.message || '未知错误'}`);
    }
  };

  // 手动查询结果
  const handleQueryResult = async () => {
    if (!quizId) {
      message.error('请先上传试卷');
      return;
    }

    setProcessing(true);

    try {
      const result = await getQuizResult(quizId);
      setResult(result);

      if (result.status === 'completed') {
        message.success(`处理完成！质量评分：${result.quality_score?.score}/100`);
      } else if (result.status === 'failed') {
        message.error(`处理失败：${result.error_message}`);
      } else if (result.status === 'processing') {
        message.info('正在处理中，请稍后再查询...');
      }
    } catch (error: any) {
      console.error('查询失败:', error);
      message.error(`查询失败: ${error.response?.data?.detail || error.message}`);
    } finally {
      setProcessing(false);
    }
  };

  // 根据ID查询试卷
  const handleQueryById = async (values: any) => {
    const id = values.quizId?.trim();
    if (!id) {
      message.error('请输入试卷ID');
      return;
    }

    setProcessing(true);
    setQuizId(id);
    setResult(null);

    try {
      const result = await getQuizResult(id);
      setResult(result);

      if (result.status === 'completed') {
        message.success(`查询成功！质量评分：${result.quality_score?.score}/100`);
      } else if (result.status === 'failed') {
        message.error(`处理失败：${result.error_message}`);
      } else if (result.status === 'processing') {
        message.info('试卷正在处理中，请稍后再查询...');
      }
    } catch (error: any) {
      console.error('查询失败:', error);
      message.error(`查询失败: ${error.response?.data?.detail || error.message}`);
      setQuizId('');
    } finally {
      setProcessing(false);
    }
  };

  // 下载结构化内容
  const downloadStructuredContent = () => {
    if (!result || !result.structured_content) return;

    const blob = new Blob([result.structured_content], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${result.exam_title || result.file_name}_结构化.md`;
    link.click();
    URL.revokeObjectURL(url);
  };

  // 渲染质量评分
  const renderQualityScore = () => {
    if (!result?.quality_score) return null;

    const { score, completeness, format, fields, knowledge_points, question_type, issues, suggestions } =
      result.quality_score;

    return (
      <Card title="质量评分" style={{ marginTop: 16 }}>
        <Row gutter={16}>
          <Col span={8}>
            <Statistic
              title="总分"
              value={score}
              suffix="/ 100"
              valueStyle={{ color: score >= 80 ? '#3f8600' : score >= 60 ? '#faad14' : '#cf1322' }}
            />
          </Col>
          <Col span={4}>
            <Statistic title="完整性" value={completeness} suffix="/ 20" />
          </Col>
          <Col span={4}>
            <Statistic title="格式" value={format} suffix="/ 20" />
          </Col>
          <Col span={4}>
            <Statistic title="字段" value={fields} suffix="/ 20" />
          </Col>
          <Col span={4}>
            <Statistic title="知识点" value={knowledge_points} suffix="/ 20" />
          </Col>
          <Col span={4}>
            <Statistic title="题型" value={question_type} suffix="/ 20" />
          </Col>
        </Row>

        {issues && issues.length > 0 && (
          <div style={{ marginTop: 16 }}>
            <h4>发现的问题：</h4>
            {issues.map((issue, index) => (
              <Tag color="error" key={index} style={{ marginBottom: 8 }}>
                {issue}
              </Tag>
            ))}
          </div>
        )}

        {suggestions && suggestions.length > 0 && (
          <div style={{ marginTop: 16 }}>
            <h4>改进建议：</h4>
            {suggestions.map((suggestion, index) => (
              <Tag color="warning" key={index} style={{ marginBottom: 8 }}>
                {suggestion}
              </Tag>
            ))}
          </div>
        )}
      </Card>
    );
  };

  // 渲染元数据
  const renderMetadata = () => {
    if (!result?.metadata) return null;

    return (
      <Card title="文档元数据" style={{ marginTop: 16 }}>
        <Row gutter={[16, 16]}>
          <Col span={8}>
            <Statistic title="文件名" value={result.metadata.filename || '-'} />
          </Col>
          <Col span={8}>
            <Statistic title="文件大小" value={result.metadata.file_size || 0} suffix="bytes" />
          </Col>
          <Col span={8}>
            <Statistic title="内容长度" value={result.metadata.content_length || 0} suffix="字符" />
          </Col>
          <Col span={6}>
            <Statistic title="行内公式" value={result.metadata.inline_formulas_count || 0} />
          </Col>
          <Col span={6}>
            <Statistic title="块级公式" value={result.metadata.block_formulas_count || 0} />
          </Col>
          <Col span={6}>
            <Statistic title="图片数量" value={result.metadata.images_count || 0} />
          </Col>
          <Col span={6}>
            <Statistic title="知识点数" value={result.metadata.knowledge_points_count || 0} />
          </Col>
        </Row>

        {result.metadata.knowledge_points && result.metadata.knowledge_points.length > 0 && (
          <div style={{ marginTop: 16 }}>
            <h4>使用的知识点：</h4>
            <Space wrap>
              {result.metadata.knowledge_points.map((kp: string, index: number) => (
                <Tag color="blue" key={index}>
                  {kp}
                </Tag>
              ))}
            </Space>
          </div>
        )}
      </Card>
    );
  };

  return (
    <div style={{ padding: '24px' }}>
      <h1>试卷结构化上传测试</h1>
      <p style={{ color: '#666', marginBottom: 24 }}>
        上传DOCX格式的试卷，系统会自动提取文本、公式、图片，并进行结构化处理。
      </p>

      <Row gutter={16}>
        {/* 左侧：上传表单 */}
        <Col xs={24} lg={12}>
          <Card title="上传试卷">
        <Form form={form} layout="vertical" onFinish={handleUpload}>
          <Form.Item
            name="subject"
            label="学科"
            rules={[{ required: true, message: '请选择学科' }]}
          >
            <Select placeholder="请选择学科" style={{ width: '100%' }}>
              {subjects.map((subject) => (
                <Option key={subject} value={subject}>
                  {subject}
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item
            name="examTitle"
            label="试卷标题（可选）"
            extra="如果不填写，系统会自动从文档中提取"
          >
            <Input placeholder="例如：2025年河南省普通高中学业水平选择性考试仿真模拟试卷（二）" />
          </Form.Item>

          <Form.Item label="试卷文件" required>
            <Upload
              fileList={fileList}
              beforeUpload={(file) => {
                // 检查文件格式
                if (!file.name.endsWith('.docx')) {
                  message.error('仅支持DOCX格式的文件');
                  return false;
                }

                setFileList([file as any]);
                setSelectedFile(file);
                return false; // 阻止自动上传
              }}
              onRemove={() => {
                setFileList([]);
                setSelectedFile(null);
              }}
              maxCount={1}
            >
              <Button icon={<UploadOutlined />}>选择DOCX文件</Button>
            </Upload>
          </Form.Item>

          <Form.Item>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                loading={uploading}
                disabled={!selectedFile}
                size="large"
              >
                {uploading ? '上传中...' : '上传试卷'}
              </Button>
              {quizId && (
                <Button
                  type="default"
                  onClick={handleQueryResult}
                  loading={processing}
                  size="large"
                  icon={<SyncOutlined />}
                >
                  查询结果
                </Button>
              )}
            </Space>
          </Form.Item>
        </Form>

            {/* 显示上传成功的Quiz ID */}
            {quizId && (
              <Alert
                message="上传成功"
                description={
                  <div>
                    <p>试卷ID: <strong>{quizId}</strong></p>
                    <p>试卷正在后台处理中，点击"查询结果"按钮查看处理进度</p>
                  </div>
                }
                type="success"
                showIcon
                style={{ marginTop: 16 }}
              />
            )}
          </Card>
        </Col>

        {/* 右侧：根据ID查询 */}
        <Col xs={24} lg={12}>
          <Card title="根据ID查询试卷">
            <Form form={queryForm} layout="vertical" onFinish={handleQueryById}>
              <Form.Item
                name="quizId"
                label="试卷ID"
                rules={[{ required: true, message: '请输入试卷ID' }]}
                extra="输入之前上传获得的试卷ID，可以查看处理结果"
              >
                <Input
                  placeholder="例如: 67568abc123def456789abcd"
                  size="large"
                />
              </Form.Item>

              <Form.Item>
                <Button
                  type="primary"
                  htmlType="submit"
                  loading={processing}
                  size="large"
                  icon={<SearchOutlined />}
                  block
                >
                  {processing ? '查询中...' : '查询试卷'}
                </Button>
              </Form.Item>
            </Form>

            <Divider />

            <Alert
              message="使用说明"
              description={
                <ul style={{ margin: 0, paddingLeft: 20 }}>
                  <li>上传试卷后会返回一个试卷ID</li>
                  <li>使用该ID可以随时查询处理进度和结果</li>
                  <li>处理通常需要10-30秒，取决于试卷复杂度</li>
                  <li>可以分享ID给其他人查看结果</li>
                </ul>
              }
              type="info"
              showIcon
            />
          </Card>
        </Col>
      </Row>

      {/* 查询状态提示 */}
      {processing && (
        <Card title="查询中" style={{ marginTop: 16 }}>
          <Spin spinning={processing}>
            <div style={{ textAlign: 'center', padding: '40px 0' }}>
              <SyncOutlined spin style={{ fontSize: 48, color: '#1890ff' }} />
              <p style={{ marginTop: 16 }}>
                正在查询试卷处理状态...
              </p>
            </div>
          </Spin>
        </Card>
      )}

      {/* 处理结果 */}
      {result && (
        <>
          {/* 基本信息 */}
          <Card
            title="处理结果"
            extra={
              result.status === 'completed' && (
                <Button
                  type="primary"
                  icon={<DownloadOutlined />}
                  onClick={downloadStructuredContent}
                >
                  下载结构化内容
                </Button>
              )
            }
            style={{ marginTop: 16 }}
          >
            <Row gutter={16}>
              <Col span={6}>
                <Statistic title="文件名" value={result.file_name} />
              </Col>
              <Col span={6}>
                <Statistic title="学科" value={result.subject} />
              </Col>
              <Col span={6}>
                <Statistic title="试卷标题" value={result.exam_title} />
              </Col>
              <Col span={6}>
                <div>
                  <div style={{ fontSize: 14, color: '#666' }}>状态</div>
                  {result.status === 'completed' && (
                    <Tag icon={<CheckCircleOutlined />} color="success">
                      处理完成
                    </Tag>
                  )}
                  {result.status === 'failed' && (
                    <Tag icon={<CloseCircleOutlined />} color="error">
                      处理失败
                    </Tag>
                  )}
                  {result.status === 'processing' && (
                    <Tag icon={<SyncOutlined spin />} color="processing">
                      处理中
                    </Tag>
                  )}
                </div>
              </Col>
            </Row>

            {result.status === 'failed' && result.error_message && (
              <Alert
                message="处理失败"
                description={result.error_message}
                type="error"
                showIcon
                style={{ marginTop: 16 }}
              />
            )}
          </Card>

          {/* 质量评分 */}
          {result.status === 'completed' && renderQualityScore()}

          {/* 元数据 */}
          {result.status === 'completed' && renderMetadata()}

          {/* 内容对比 */}
          {result.status === 'completed' && (
            <Card title="内容对比" style={{ marginTop: 16 }}>
              <Tabs defaultActiveKey="structured">
                <TabPane tab="结构化内容" key="structured">
                  <div style={{ background: '#f5f5f5', padding: 16, borderRadius: 4 }}>
                    <ReactMarkdown
                      remarkPlugins={[remarkMath]}
                      rehypePlugins={[rehypeKatex, rehypeRaw]}
                    >
                      {result.structured_content || ''}
                    </ReactMarkdown>
                  </div>
                </TabPane>

                <TabPane tab="原始Markdown" key="original">
                  <div style={{ background: '#f5f5f5', padding: 16, borderRadius: 4 }}>
                    <ReactMarkdown
                      remarkPlugins={[remarkMath]}
                      rehypePlugins={[rehypeKatex, rehypeRaw]}
                    >
                      {result.original_content || ''}
                    </ReactMarkdown>
                  </div>
                </TabPane>

                <TabPane tab="结构化源码" key="structured-source">
                  <TextArea
                    value={result.structured_content || ''}
                    rows={20}
                    readOnly
                    style={{ fontFamily: 'monospace' }}
                  />
                </TabPane>

                <TabPane tab="原始源码" key="original-source">
                  <TextArea
                    value={result.original_content || ''}
                    rows={20}
                    readOnly
                    style={{ fontFamily: 'monospace' }}
                  />
                </TabPane>
              </Tabs>
            </Card>
          )}
        </>
      )}
    </div>
  );
};

export default QuizUploadTest;
