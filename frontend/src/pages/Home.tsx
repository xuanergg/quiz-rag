import React from 'react'
import { Typography, Card, Row, Col, Button } from 'antd'
import { useNavigate } from 'react-router-dom'
import { DatabaseOutlined, QuestionCircleOutlined } from '@ant-design/icons'
import MainLayout from '../components/Layout/MainLayout'

const { Title, Paragraph } = Typography

const Home: React.FC = () => {
  const navigate = useNavigate()

  return (
    <MainLayout>
      <div style={{ maxWidth: 1200, margin: '0 auto' }}>
        <Title level={2}>欢迎使用 Quiz RAG 系统</Title>
        <Paragraph>
          这是一个基于 RAG (Retrieval-Augmented Generation) 的智能问答系统，
          帮助您管理知识库并进行智能问答。
        </Paragraph>

        <Row gutter={[16, 16]} style={{ marginTop: 32 }}>
          <Col xs={24} md={12}>
            <Card
              hoverable
              onClick={() => navigate('/knowledge-base')}
              style={{ height: '100%' }}
            >
              <div style={{ textAlign: 'center', padding: '20px 0' }}>
                <DatabaseOutlined style={{ fontSize: 48, color: '#1890ff' }} />
                <Title level={3}>知识库管理</Title>
                <Paragraph>
                  创建和管理您的知识库，上传文档数据集，
                  系统会自动解析并构建向量索引。
                </Paragraph>
                <Button type="primary" onClick={() => navigate('/knowledge-base')}>
                  进入知识库
                </Button>
              </div>
            </Card>
          </Col>

          <Col xs={24} md={12}>
            <Card
              hoverable
              onClick={() => navigate('/qa')}
              style={{ height: '100%' }}
            >
              <div style={{ textAlign: 'center', padding: '20px 0' }}>
                <QuestionCircleOutlined style={{ fontSize: 48, color: '#52c41a' }} />
                <Title level={3}>智能问答</Title>
                <Paragraph>
                  基于您的知识库内容进行智能问答，
                  获取准确、相关的答案和参考来源。
                </Paragraph>
                <Button type="primary" onClick={() => navigate('/qa')}>
                  开始问答
                </Button>
              </div>
            </Card>
          </Col>
        </Row>
      </div>
    </MainLayout>
  )
}

export default Home
