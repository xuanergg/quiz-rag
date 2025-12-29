import React, { useEffect, useRef, useState } from 'react';
import { Input, Button, Space, Card } from 'antd';
import { SendOutlined } from '@ant-design/icons';
import MessageItem from './MessageItem';
import './ChatBox.css';

const { TextArea } = Input;

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

interface ChatBoxProps {
  messages: Message[];
  onSendMessage: (content: string) => void;
  loading?: boolean;
  placeholder?: string;
}

const ChatBox: React.FC<ChatBoxProps> = ({
  messages,
  onSendMessage,
  loading = false,
  placeholder = 'Type your question here...',
}) => {
  const [inputValue, setInputValue] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messageListRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSend = () => {
    const trimmedValue = inputValue.trim();
    if (trimmedValue && !loading) {
      onSendMessage(trimmedValue);
      setInputValue('');
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    // Send on Ctrl+Enter or Cmd+Enter
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-box">
      <Card className="chat-card" bordered={false}>
        {/* Message List */}
        <div className="message-list" ref={messageListRef}>
          {messages.length === 0 ? (
            <div className="empty-messages">
              <p>No messages yet. Start a conversation!</p>
            </div>
          ) : (
            messages.map((message) => (
              <MessageItem key={message.id} message={message} />
            ))
          )}
          {/* Loading indicator */}
          {loading && (
            <div className="loading-message">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="input-area">
          <Space.Compact style={{ width: '100%' }}>
            <TextArea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyPress}
              placeholder={placeholder}
              autoSize={{ minRows: 1, maxRows: 4 }}
              disabled={loading}
              className="message-input"
            />
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={handleSend}
              disabled={!inputValue.trim() || loading}
              className="send-button"
            >
              Send
            </Button>
          </Space.Compact>
          <div className="input-hint">
            Press Ctrl+Enter to send
          </div>
        </div>
      </Card>
    </div>
  );
};

export default ChatBox;
