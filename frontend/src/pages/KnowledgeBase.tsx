/**
 * Knowledge Base Management Page Component
 * Manages knowledge bases and their datasets
 */
import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Layout,
  Typography,
  Table,
  Button,
  Modal,
  Form,
  Input,
  Upload,
  message,
  Space,
  Card,
  Tag,
  Popconfirm,
  Spin,
  Row,
  Col,
  Progress,
} from 'antd';
import {
  PlusOutlined,
  DeleteOutlined,
  UploadOutlined,
  FileOutlined,
  ReloadOutlined,
  QuestionCircleOutlined,
} from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import type { UploadFile } from 'antd/es/upload/interface';
import { knowledgeBaseService, KnowledgeBase as KB, Dataset } from '../services/knowledgeBase';
import { authService } from '../services/auth';
import MainLayout from '../components/Layout/MainLayout';
const { Title, Text } = Typography;
const { TextArea } = Input;

interface CreateKBFormValues {
  name: string;
  description?: string;
}

interface UploadDatasetFormValues {
  name: string;
  subject?: string;
}

/**
 * Knowledge Base Management page
 * Features:
 * - List all knowledge bases
 * - Create new knowledge base
 * - Delete knowledge base
 * - View datasets in each KB
 * - Upload datasets
 * - Monitor upload/parse status
 */
const KnowledgeBase: React.FC = () => {
  const navigate = useNavigate();
  const [form] = Form.useForm();
  const [uploadForm] = Form.useForm();

  // State management
  const [loading, setLoading] = useState(false);
  const [knowledgeBases, setKnowledgeBases] = useState<KB[]>([]);
  const [selectedKB, setSelectedKB] = useState<KB | null>(null);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [datasetsLoading, setDatasetsLoading] = useState(false);

  // Modal states
  const [createModalVisible, setCreateModalVisible] = useState(false);
  const [uploadModalVisible, setUploadModalVisible] = useState(false);
  const [uploadFileList, setUploadFileList] = useState<UploadFile[]>([]);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);

  // Check authentication
  useEffect(() => {
    if (!authService.isAuthenticated()) {
      navigate('/login', { replace: true });
      return;
    }
    loadKnowledgeBases();
  }, [navigate]);

  // Auto-refresh datasets every 5 seconds when a KB is selected
  useEffect(() => {
    if (!selectedKB) return;

    const interval = setInterval(() => {
      loadDatasets(selectedKB.id);
    }, 5000);

    return () => clearInterval(interval);
  }, [selectedKB]);

  /**
   * Load all knowledge bases
   */
  const loadKnowledgeBases = async () => {
    setLoading(true);
    try {
      const response = await knowledgeBaseService.getKnowledgeBases();
      setKnowledgeBases(response.items || []);
    } catch (error) {
      message.error('加载知识库列表失败');
      console.error('Load KB error:', error);
    } finally {
      setLoading(false);
    }
  };

  /**
   * Load datasets for a knowledge base
   */
  const loadDatasets = async (kbId: string) => {
    setDatasetsLoading(true);
    try {
      const response = await knowledgeBaseService.getDatasets(kbId);
      setDatasets(response.items || []);
    } catch (error) {
      message.error('加载数据集列表失败');
      console.error('Load datasets error:', error);
    } finally {
      setDatasetsLoading(false);
    }
  };

  /**
   * Handle knowledge base row click
   */
  const handleKBClick = (kb: KB) => {
    setSelectedKB(kb);
    loadDatasets(kb.id);
  };

  /**
   * Create new knowledge base
   */
  const handleCreateKB = async (values: CreateKBFormValues) => {
    try {
      await knowledgeBaseService.createKnowledgeBase(values);
      message.success('知识库创建成功');
      setCreateModalVisible(false);
      form.resetFields();
      loadKnowledgeBases();
    } catch (error) {
      message.error('创建知识库失败');
      console.error('Create KB error:', error);
    }
  };

  /**
   * Delete knowledge base
   */
  const handleDeleteKB = async (id: string) => {
    try {
      await knowledgeBaseService.deleteKnowledgeBase(id);
      message.success('知识库删除成功');
      if (selectedKB?.id === id) {
        setSelectedKB(null);
        setDatasets([]);
      }
      loadKnowledgeBases();
    } catch (error) {
      message.error('删除知识库失败');
      console.error('Delete KB error:', error);
    }
  };

  /**
   * Upload dataset
   */
  const handleUploadDataset = async (values: UploadDatasetFormValues) => {
    if (!selectedKB) {
      message.error('请先选择一个知识库');
      return;
    }

    if (uploadFileList.length === 0) {
      message.error('请选择要上传的文件');
      return;
    }

    const file = uploadFileList[0].originFileObj as File;

    if (!file) {
      message.error('文件无效');
      return;
    }

    setUploading(true);
    setUploadProgress(0);

    try {
      await knowledgeBaseService.uploadDataset(
        selectedKB.id,
        file,
        values.name,
        values.subject || '通用',
        (progress) => {
          setUploadProgress(progress);
        }
      );
      message.success('文件上传成功，正在后台处理，请稍后刷新查看状态');
      setUploadModalVisible(false);
      uploadForm.resetFields();
      setUploadFileList([]);
      setUploadProgress(0);
      loadDatasets(selectedKB.id);
    } catch (error) {
      message.error('数据集上传失败');
      console.error('Upload error:', error);
    } finally {
      setUploading(false);
    }
  };

  /**
   * Delete dataset
   */
  const handleDeleteDataset = async (id: string) => {
    try {
      await knowledgeBaseService.deleteDataset(id);
      message.success('数据集删除成功');
      if (selectedKB) {
        loadDatasets(selectedKB.id);
      }
    } catch (error) {
      message.error('删除数据集失败');
      console.error('Delete dataset error:', error);
    }
  };

  /**
   * Get status tag color
   */
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'success';
      case 'failed':
        return 'error';
      case 'uploading':
      case 'parsing':
        return 'processing';
      default:
        return 'default';
    }
  };

  // Knowledge bases table columns
  const kbColumns: ColumnsType<KB> = [
    {
      title: '名称',
      dataIndex: 'name',
      key: 'name',
      width: '30%',
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description',
      width: '40%',
      render: (text) => text || '-',
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: '20%',
      render: (text) => new Date(text).toLocaleString('zh-CN'),
    },
    {
      title: '操作',
      key: 'actions',
      width: '10%',
      render: (_, record) => (
        <Space>
          <Popconfirm
            title="删除知识库"
            description="确定要删除这个知识库吗？"
            onConfirm={() => handleDeleteKB(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button type="link" danger icon={<DeleteOutlined />} />
          </Popconfirm>
        </Space>
      ),
    },
  ];

  // Datasets table columns
  const datasetColumns: ColumnsType<Dataset> = [
    {
      title: '名称',
      dataIndex: 'name',
      key: 'name',
      width: '25%',
    },
    {
      title: '文件名',
      dataIndex: 'file_name',
      key: 'file_name',
      width: '25%',
      render: (text) => (
        <Space>
          <FileOutlined />
          <Text>{text}</Text>
        </Space>
      ),
    },
    {
      title: '上传状态',
      dataIndex: 'upload_status',
      key: 'upload_status',
      width: '15%',
      render: (status) => <Tag color={getStatusColor(status)}>{status}</Tag>,
    },
    {
      title: '解析状态',
      dataIndex: 'parsed_status',
      key: 'parsed_status',
      width: '15%',
      render: (status) => <Tag color={getStatusColor(status)}>{status}</Tag>,
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: '15%',
      render: (text) => new Date(text).toLocaleString('zh-CN'),
    },
    {
      title: '操作',
      key: 'actions',
      width: '5%',
      render: (_, record) => (
        <Popconfirm
          title="删除数据集"
          description="确定要删除这个数据集吗？"
          onConfirm={() => handleDeleteDataset(record.id)}
          okText="确定"
          cancelText="取消"
        >
          <Button type="link" danger icon={<DeleteOutlined />} />
        </Popconfirm>
      ),
    },
  ];

  return (
    <MainLayout>
      <Space direction="vertical" size="large" style={{ width: '100%' }}>
          {/* Header */}
          <Row justify="space-between" align="middle">
            <Col>
              <Title level={2}>知识库管理</Title>
            </Col>
            <Col>
              <Space>
                <Button
                  icon={<QuestionCircleOutlined />}
                  onClick={() => navigate('/qa')}
                >
                  智能问答
                </Button>
                <Button
                  icon={<ReloadOutlined />}
                  onClick={loadKnowledgeBases}
                  loading={loading}
                >
                  刷新
                </Button>
                <Button
                  type="primary"
                  icon={<PlusOutlined />}
                  onClick={() => setCreateModalVisible(true)}
                >
                  创建知识库
                </Button>
              </Space>
            </Col>
          </Row>

          {/* Knowledge Bases Table */}
          <Card title="知识库列表" bordered={false}>
            <Table
              columns={kbColumns}
              dataSource={knowledgeBases}
              rowKey="id"
              loading={loading}
              onRow={(record) => ({
                onClick: () => handleKBClick(record),
                style: {
                  cursor: 'pointer',
                  backgroundColor: selectedKB?.id === record.id ? '#e6f7ff' : undefined,
                },
              })}
              pagination={{ pageSize: 10 }}
            />
          </Card>

          {/* Datasets Table */}
          {selectedKB && (
            <Card
              title={`"${selectedKB.name}" 中的数据集`}
              bordered={false}
              extra={
                <Button
                  type="primary"
                  icon={<UploadOutlined />}
                  onClick={() => setUploadModalVisible(true)}
                >
                  上传数据集
                </Button>
              }
            >
              <Table
                columns={datasetColumns}
                dataSource={datasets}
                rowKey="id"
                loading={datasetsLoading}
                pagination={{ pageSize: 10 }}
              />
            </Card>
          )}
        </Space>

      {/* Create KB Modal */}
        <Modal
          title="创建知识库"
          open={createModalVisible}
          onCancel={() => {
            setCreateModalVisible(false);
            form.resetFields();
          }}
          footer={null}
        >
          <Form form={form} onFinish={handleCreateKB} layout="vertical">
            <Form.Item
              name="name"
              label="名称"
              rules={[
                { required: true, message: '请输入知识库名称！' },
                { max: 100, message: '名称最多100个字符' },
              ]}
            >
              <Input placeholder="输入知识库名称" />
            </Form.Item>

            <Form.Item
              name="description"
              label="描述"
              rules={[{ max: 500, message: '描述最多500个字符' }]}
            >
              <TextArea
                rows={4}
                placeholder="输入知识库描述（可选）"
              />
            </Form.Item>

            <Form.Item>
              <Space>
                <Button type="primary" htmlType="submit">
                  创建
                </Button>
                <Button
                  onClick={() => {
                    setCreateModalVisible(false);
                    form.resetFields();
                  }}
                >
                  取消
                </Button>
              </Space>
            </Form.Item>
          </Form>
        </Modal>

        {/* Upload Dataset Modal */}
        <Modal
          title="上传数据集"
          open={uploadModalVisible}
          onCancel={() => {
            setUploadModalVisible(false);
            uploadForm.resetFields();
            setUploadFileList([]);
            setUploadProgress(0);
          }}
          footer={null}
        >
          <Form form={uploadForm} onFinish={handleUploadDataset} layout="vertical">
            <Form.Item
              name="name"
              label="数据集名称"
              rules={[
                { required: true, message: '请输入数据集名称！' },
                { max: 100, message: '名称最多100个字符' },
              ]}
            >
              <Input placeholder="输入数据集名称" />
            </Form.Item>

            <Form.Item
              name="subject"
              label="学科"
              rules={[{ max: 50, message: '学科名称最多50个字符' }]}
            >
              <Input placeholder="输入学科名称（如：数学、物理、化学等，默认为「通用」）" />
            </Form.Item>

            <Form.Item label="文件" required>
              <Upload
                fileList={uploadFileList}
                beforeUpload={(file) => {
                  const uploadFile: UploadFile = {
                    uid: '-1',
                    name: file.name,
                    status: 'done',
                    originFileObj: file,
                  };
                  setUploadFileList([uploadFile]);
                  return false;
                }}
                onRemove={() => {
                  setUploadFileList([]);
                }}
                maxCount={1}
                accept=".pdf,.doc,.docx,.txt,.md"
              >
                <Button icon={<UploadOutlined />}>选择文件</Button>
              </Upload>
              <Text type="secondary" style={{ fontSize: 12 }}>
                支持的格式: PDF, DOC, DOCX, TXT, MD
              </Text>
            </Form.Item>

            {uploading && uploadProgress > 0 && (
              <Form.Item>
                <Progress
                  percent={uploadProgress}
                  status={uploadProgress < 100 ? 'active' : 'success'}
                  strokeColor={{
                    '0%': '#108ee9',
                    '100%': '#87d068',
                  }}
                />
                <Text type="secondary" style={{ fontSize: 12 }}>
                  {uploadProgress < 100
                    ? '正在上传文件...'
                    : '上传完成，正在后台处理...'}
                </Text>
              </Form.Item>
            )}

            <Form.Item>
              <Space>
                <Button type="primary" htmlType="submit" loading={uploading}>
                  上传
                </Button>
                <Button
                  onClick={() => {
                    setUploadModalVisible(false);
                    uploadForm.resetFields();
                    setUploadFileList([]);
                    setUploadProgress(0);
                  }}
                  disabled={uploading}
                >
                  取消
                </Button>
              </Space>
            </Form.Item>
          </Form>
        </Modal>
    </MainLayout>
  );
};

export default KnowledgeBase;
