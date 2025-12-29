/**
 * MarkdownRenderer component
 * Renders markdown content with LaTeX math support
 */
import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkMath from 'remark-math';
import remarkGfm from 'remark-gfm';
import rehypeKatex from 'rehype-katex';
import 'katex/dist/katex.min.css';
import './MarkdownRenderer.css';

interface MarkdownRendererProps {
  content: string;
  className?: string;
}

/**
 * Component for rendering markdown with math equations
 * Supports:
 * - GitHub Flavored Markdown (tables, strikethrough, etc.)
 * - LaTeX math equations (inline: $...$ and block: $$...$$)
 * - Images
 */
const MarkdownRenderer: React.FC<MarkdownRendererProps> = ({ content, className }) => {
  return (
    <div className={`markdown-renderer ${className || ''}`}>
      <ReactMarkdown
        remarkPlugins={[remarkMath, remarkGfm]}
        rehypePlugins={[rehypeKatex]}
        components={{
          // Customize code blocks
          code({ node, inline, className, children, ...props }) {
            return inline ? (
              <code className="markdown-code-inline" {...props}>
                {children}
              </code>
            ) : (
              <pre className="markdown-pre">
                <code className={`markdown-code-block ${className || ''}`} {...props}>
                  {children}
                </code>
              </pre>
            );
          },
          // Customize links to open in new tab
          a({ node, children, href, ...props }) {
            return (
              <a
                href={href}
                target="_blank"
                rel="noopener noreferrer"
                className="markdown-link"
                {...props}
              >
                {children}
              </a>
            );
          },
          // Customize images - IMPORTANT for displaying images
          img({ node, src, alt, ...props }) {
            return (
              <img
                src={src}
                alt={alt || '图片'}
                className="markdown-img"
                loading="lazy"
                {...props}
              />
            );
          },
          // Customize headings
          h1: ({ node, ...props }) => <h1 className="markdown-h1" {...props} />,
          h2: ({ node, ...props }) => <h2 className="markdown-h2" {...props} />,
          h3: ({ node, ...props }) => <h3 className="markdown-h3" {...props} />,
          h4: ({ node, ...props }) => <h4 className="markdown-h4" {...props} />,
          // Customize paragraphs
          p: ({ node, ...props }) => <p className="markdown-p" {...props} />,
          // Customize lists
          ul: ({ node, ...props }) => <ul className="markdown-ul" {...props} />,
          ol: ({ node, ...props }) => <ol className="markdown-ol" {...props} />,
          li: ({ node, ...props }) => <li className="markdown-li" {...props} />,
          // Customize tables
          table: ({ node, ...props }) => (
            <div className="markdown-table-wrapper">
              <table className="markdown-table" {...props} />
            </div>
          ),
          thead: ({ node, ...props }) => <thead className="markdown-thead" {...props} />,
          tbody: ({ node, ...props }) => <tbody className="markdown-tbody" {...props} />,
          tr: ({ node, ...props }) => <tr className="markdown-tr" {...props} />,
          th: ({ node, ...props }) => <th className="markdown-th" {...props} />,
          td: ({ node, ...props }) => <td className="markdown-td" {...props} />,
          // Customize blockquote
          blockquote: ({ node, ...props }) => (
            <blockquote className="markdown-blockquote" {...props} />
          ),
          // Customize hr
          hr: ({ node, ...props }) => <hr className="markdown-hr" {...props} />,
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
};

export default MarkdownRenderer;
