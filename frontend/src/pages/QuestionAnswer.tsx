/**
 * Question & Answer Page Component with Conversation List
 * ChatGPT-like interface with conversation history
 */
import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Layout,
  Typography,
  Select,
  Input,
  Button,
  List,
  Space,
  message,
  Spin,
  Empty,
  Avatar,
  Divider,
  Popconfirm,
  Modal,
} from 'antd';
import {
  SendOutlined,
  UserOutlined,
  RobotOutlined,
  PlusOutlined,
  DeleteOutlined,
  EditOutlined,
  MessageOutlined,
} from '@ant-design/icons';
import { knowledgeBaseService, KnowledgeBase } from '../services/knowledgeBase';
import { qaService } from '../services/qa';
import { authService } from '../services/auth';
import MarkdownRenderer from '../components/Common/MarkdownRenderer';
import type { Message, Conversation } from '../types';

const { Sider, Content } = Layout;
const { Title, Text } = Typography;
const { TextArea } = Input;

/**
 * Question & Answer page with conversation list
 */
const QuestionAnswer: React.FC = () => {
  const navigate = useNavigate();

  // State management
  const [loading, setLoading] = useState(false);
  const [knowledgeBases, setKnowledgeBases] = useState<KnowledgeBase[]>([]);
  const [selectedKB, setSelectedKB] = useState<string | undefined>(undefined);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [currentConversation, setCurrentConversation] = useState<Conversation | null>(null);
  const [inputValue, setInputValue] = useState('');
  const [streaming, setStreaming] = useState(false);
  const [currentStreamText, setCurrentStreamText] = useState('');
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  // Refs
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const abortStreamRef = useRef<(() => void) | null>(null);

  // Load conversations from localStorage
  useEffect(() => {
    const stored = localStorage.getItem('conversations');
    if (stored) {
      try {
        const parsed = JSON.parse(stored);
        setConversations(parsed);
      } catch (e) {
        console.error('Failed to parse conversations:', e);
      }
    }
  }, []);

  // Save conversations to localStorage
  useEffect(() => {
    if (conversations.length > 0) {
      localStorage.setItem('conversations', JSON.stringify(conversations));
    }
  }, [conversations]);

  // Check authentication
  useEffect(() => {
    if (!authService.isAuthenticated()) {
      navigate('/login', { replace: true });
      return;
    }
    loadKnowledgeBases();
  }, [navigate]);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    scrollToBottom();
  }, [currentConversation?.messages, currentStreamText]);

  /**
   * Scroll to bottom of messages
   */
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  /**
   * Load all knowledge bases
   */
  const loadKnowledgeBases = async () => {
    setLoading(true);
    try {
      const response = await knowledgeBaseService.getKnowledgeBases();
      setKnowledgeBases(response.items || []);

      // Auto-select first KB if available
      if (response.items && response.items.length > 0) {
        setSelectedKB(response.items[0].id);
      }
    } catch (error) {
      message.error('加载知识库列表失败');
      console.error('Load KB error:', error);
    } finally {
      setLoading(false);
    }
  };

  /**
   * Create new conversation
   */
  const handleCreateConversation = () => {
    if (!selectedKB) {
      message.warning('请先选择一个知识库');
      return;
    }

    const kbName = knowledgeBases.find(kb => kb.id === selectedKB)?.name || '';
    const newConversation: Conversation = {
      id: Date.now().toString(),
      title: '新对话',
      kb_id: selectedKB,
      kb_name: kbName,
      messages: [],
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };

    setConversations(prev => [newConversation, ...prev]);
    setCurrentConversation(newConversation);
  };

  /**
   * Select conversation
   */
  const handleSelectConversation = (conv: Conversation) => {
    setCurrentConversation(conv);
    setSelectedKB(conv.kb_id);
  };

  /**
   * Delete conversation
   */
  const handleDeleteConversation = (convId: string) => {
    setConversations(prev => prev.filter(c => c.id !== convId));
    if (currentConversation?.id === convId) {
      setCurrentConversation(null);
    }
    message.success('对话已删除');
  };

  /**
   * Update conversation title
   */
  const updateConversationTitle = (convId: string, firstQuestion: string) => {
    const title = firstQuestion.length > 30
      ? firstQuestion.substring(0, 30) + '...'
      : firstQuestion;

    setConversations(prev =>
      prev.map(c =>
        c.id === convId ? { ...c, title, updated_at: new Date().toISOString() } : c
      )
    );
  };

  /**
   * Handle question submission
   */
  const handleAskQuestion = async () => {
    if (!selectedKB) {
      message.warning('请先选择一个知识库');
      return;
    }

    if (!inputValue.trim()) {
      message.warning('请输入问题');
      return;
    }

    // Create conversation if not exists
    let conversation = currentConversation;
    if (!conversation) {
      const kbName = knowledgeBases.find(kb => kb.id === selectedKB)?.name || '';
      conversation = {
        id: Date.now().toString(),
        title: '新对话',
        kb_id: selectedKB,
        kb_name: kbName,
        messages: [],
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      };
      setConversations(prev => [conversation as Conversation, ...prev]);
      setCurrentConversation(conversation);
    }

    const question = inputValue.trim();

    // Update title if first message
    if (conversation.messages.length === 0) {
      updateConversationTitle(conversation.id, question);
    }

    // Add user message
    const userMessage: Message = {
      role: 'user',
      content: question,
      timestamp: new Date().toISOString(),
    };

    const updatedMessages = [...conversation.messages, userMessage];
    const updatedConversation = {
      ...conversation,
      messages: updatedMessages,
      updated_at: new Date().toISOString(),
    };

    setCurrentConversation(updatedConversation);
    setConversations(prev =>
      prev.map(c => (c.id === conversation!.id ? updatedConversation : c))
    );

    setInputValue('');
    setStreaming(true);
    setCurrentStreamText('');

    try {
      // Use streaming API
      let fullAnswer = '';

      const abortStream = qaService.askQuestionStream(
        selectedKB,
        question,
        (chunk: string) => {
          fullAnswer += chunk;
          setCurrentStreamText(fullAnswer);
        },
        (error: Error) => {
          console.error('Stream error:', error);
          message.error('获取回答失败');
          setStreaming(false);
          setCurrentStreamText('');
        },
        () => {
          // Handle completion
          const assistantMessage: Message = {
            role: 'assistant',
            content: fullAnswer,
            timestamp: new Date().toISOString(),
          };

          const finalMessages = [...updatedMessages, assistantMessage];
          const finalConversation = {
            ...updatedConversation,
            messages: finalMessages,
            updated_at: new Date().toISOString(),
          };

          setCurrentConversation(finalConversation);
          setConversations(prev =>
            prev.map(c => (c.id === conversation!.id ? finalConversation : c))
          );
          setStreaming(false);
          setCurrentStreamText('');
          abortStreamRef.current = null;
        }
      );

      abortStreamRef.current = abortStream;
    } catch (error) {
      message.error('发送问题失败');
      console.error('Ask question error:', error);
      setStreaming(false);
      setCurrentStreamText('');
    }
  };

  /**
   * Handle input key press
   */
  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleAskQuestion();
    }
  };

  /**
   * Render a single message
   */
  const renderMessage = (msg: Message, index: number) => {
    const isUser = msg.role === 'user';

    return (
      <List.Item
        key={index}
        style={{
          padding: '16px 0',
          border: 'none',
        }}
      >
        <List.Item.Meta
          avatar={
            <Avatar
              icon={isUser ? <UserOutlined /> : <RobotOutlined />}
              style={{
                backgroundColor: isUser ? '#1890ff' : '#52c41a',
              }}
            />
          }
          title={
            <Text strong style={{ fontSize: 14 }}>
              {isUser ? '你' : '助手'}
            </Text>
          }
          description={
            <div style={{ marginTop: 8 }}>
              {isUser ? (
                <Text style={{ whiteSpace: 'pre-wrap' }}>{msg.content}</Text>
              ) : (
                <MarkdownRenderer
                  content={msg.content}
                  className="markdown-content"
                />
              )}
              <div style={{ marginTop: 8 }}>
                <Text type="secondary" style={{ fontSize: 12 }}>
                  {new Date(msg.timestamp).toLocaleString('zh-CN')}
                </Text>
              </div>
            </div>
          }
        />
      </List.Item>
    );
  };

  return (
    <Layout style={{ minHeight: '100vh' }}>
      {/* Sidebar - Conversation List */}
      <Sider
        collapsible
        collapsed={sidebarCollapsed}
        onCollapse={setSidebarCollapsed}
        width={280}
        theme="light"
        style={{
          borderRight: '1px solid #f0f0f0',
          overflow: 'auto',
          height: '100vh',
        }}
      >
        <div style={{ padding: '16px' }}>
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={handleCreateConversation}
            block
            size="large"
            style={{ marginBottom: 16 }}
          >
            {!sidebarCollapsed && '新建对话'}
          </Button>

          {!sidebarCollapsed && (
            <>
              <Text strong style={{ display: 'block', marginBottom: 8 }}>
                对话历史
              </Text>
              <List
                dataSource={conversations}
                renderItem={(conv) => (
                  <List.Item
                    key={conv.id}
                    style={{
                      padding: '12px',
                      cursor: 'pointer',
                      backgroundColor:
                        currentConversation?.id === conv.id ? '#e6f7ff' : 'transparent',
                      borderRadius: 8,
                      marginBottom: 8,
                    }}
                    onClick={() => handleSelectConversation(conv)}
                    actions={[
                      <Popconfirm
                        title="删除对话"
                        description="确定要删除这个对话吗？"
                        onConfirm={(e) => {
                          e?.stopPropagation();
                          handleDeleteConversation(conv.id);
                        }}
                        okText="确定"
                        cancelText="取消"
                      >
                        <Button
                          type="text"
                          size="small"
                          icon={<DeleteOutlined />}
                          onClick={(e) => e.stopPropagation()}
                        />
                      </Popconfirm>,
                    ]}
                  >
                    <List.Item.Meta
                      avatar={<MessageOutlined />}
                      title={
                        <Text
                          ellipsis
                          style={{
                            fontSize: 14,
                            fontWeight:
                              currentConversation?.id === conv.id ? 'bold' : 'normal',
                          }}
                        >
                          {conv.title}
                        </Text>
                      }
                      description={
                        <Text type="secondary" style={{ fontSize: 12 }}>
                          {conv.kb_name} · {conv.messages.length} 条消息
                        </Text>
                      }
                    />
                  </List.Item>
                )}
              />
            </>
          )}
        </div>
      </Sider>

      {/* Main Content Area */}
      <Content style={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
        {/* Header */}
        <div
          style={{
            padding: '16px 24px',
            borderBottom: '1px solid #f0f0f0',
            backgroundColor: '#fff',
          }}
        >
          <Space style={{ width: '100%', justifyContent: 'space-between' }}>
            <Title level={3} style={{ margin: 0 }}>
              {currentConversation ? currentConversation.title : '智能问答'}
            </Title>
            <Select
              style={{ width: 300 }}
              placeholder="选择知识库"
              value={selectedKB}
              onChange={setSelectedKB}
              loading={loading}
            >
              {knowledgeBases.map((kb) => (
                <Select.Option key={kb.id} value={kb.id}>
                  {kb.name}
                </Select.Option>
              ))}
            </Select>
          </Space>
        </div>

        {/* Messages Area */}
        <div
          style={{
            flex: 1,
            overflowY: 'auto',
            padding: '24px',
            backgroundColor: '#fafafa',
          }}
        >
          {!currentConversation || currentConversation.messages.length === 0 ? (
            !streaming && (
              <Empty
                description="还没有消息。开始提问吧！"
                style={{ marginTop: 100 }}
              />
            )
          ) : (
            <div style={{ maxWidth: 900, margin: '0 auto' }}>
              <List
                dataSource={currentConversation.messages}
                renderItem={renderMessage}
                split={false}
              />
            </div>
          )}

          {/* Streaming message */}
          {streaming && currentStreamText && (
            <div style={{ maxWidth: 900, margin: '0 auto' }}>
              <List.Item
                style={{
                  padding: '16px 0',
                  border: 'none',
                }}
              >
                <List.Item.Meta
                  avatar={
                    <Avatar
                      icon={<RobotOutlined />}
                      style={{ backgroundColor: '#52c41a' }}
                    />
                  }
                  title={
                    <Space>
                      <Text strong style={{ fontSize: 14 }}>
                        助手
                      </Text>
                      <Spin size="small" />
                    </Space>
                  }
                  description={
                    <div style={{ marginTop: 8 }}>
                      <MarkdownRenderer
                        content={currentStreamText}
                        className="markdown-content"
                      />
                    </div>
                  }
                />
              </List.Item>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div
          style={{
            padding: '16px 24px',
            borderTop: '1px solid #f0f0f0',
            backgroundColor: '#fff',
          }}
        >
          <div style={{ maxWidth: 900, margin: '0 auto' }}>
            <Space.Compact style={{ width: '100%' }}>
              <TextArea
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="在这里输入你的问题... (按回车发送，Shift+回车换行)"
                autoSize={{ minRows: 2, maxRows: 6 }}
                disabled={!selectedKB || streaming}
                style={{ flex: 1 }}
              />
              <Button
                type="primary"
                icon={<SendOutlined />}
                onClick={handleAskQuestion}
                disabled={!selectedKB || !inputValue.trim() || streaming}
                loading={streaming}
                style={{ height: 'auto', minWidth: 80 }}
              >
                发送
              </Button>
            </Space.Compact>

            {!selectedKB && (
              <Text
                type="secondary"
                style={{ display: 'block', marginTop: 8, fontSize: 12 }}
              >
                请选择一个知识库以开始提问
              </Text>
            )}
          </div>
        </div>
      </Content>

      <style>{`
        .markdown-content {
          line-height: 1.8;
        }
        .markdown-content h1,
        .markdown-content h2,
        .markdown-content h3,
        .markdown-content h4,
        .markdown-content h5,
        .markdown-content h6 {
          margin-top: 16px;
          margin-bottom: 8px;
        }
        .markdown-content p {
          margin-bottom: 12px;
        }
        .markdown-content code {
          background-color: #f5f5f5;
          padding: 2px 6px;
          border-radius: 3px;
          font-family: 'Courier New', monospace;
        }
        .markdown-content pre {
          background-color: #f5f5f5;
          padding: 12px;
          border-radius: 4px;
          overflow-x: auto;
          margin: 12px 0;
        }
        .markdown-content pre code {
          background-color: transparent;
          padding: 0;
        }
        .markdown-content ul,
        .markdown-content ol {
          margin-left: 24px;
          margin-bottom: 12px;
        }
        .markdown-content li {
          margin-bottom: 4px;
        }
        .markdown-content table {
          border-collapse: collapse;
          width: 100%;
          margin: 12px 0;
        }
        .markdown-content table th,
        .markdown-content table td {
          border: 1px solid #d9d9d9;
          padding: 8px 12px;
          text-align: left;
        }
        .markdown-content table th {
          background-color: #fafafa;
          font-weight: 600;
        }
        .markdown-content blockquote {
          border-left: 4px solid #d9d9d9;
          padding-left: 16px;
          margin: 12px 0;
          color: #595959;
        }
        .markdown-content a {
          color: #1890ff;
          text-decoration: none;
        }
        .markdown-content a:hover {
          text-decoration: underline;
        }
      `}</style>
    </Layout>
  );
};

export default QuestionAnswer;
