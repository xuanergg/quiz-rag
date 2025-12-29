import React from 'react'
import { Typography } from 'antd'
import MainLayout from '../components/Layout/MainLayout'

const { Title } = Typography

const QA: React.FC = () => {
  return (
    <MainLayout>
      <div style={{ maxWidth: 1200, margin: '0 auto' }}>
        <Title level={2}>智能问答</Title>
        <p>问答功能正在开发中...</p>
      </div>
    </MainLayout>
  )
}

export default QA
