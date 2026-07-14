import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Database } from 'lucide-react';
import { chatWithOrchestrator } from '../services/api';

const Message = ({ msg }) => {
  const isUser = msg.role === 'user';
  
  return (
    <div className={`flex gap-4 ${isUser ? 'flex-row-reverse' : ''} mb-6`}>
      <div className={`w-10 h-10 rounded-full flex items-center justify-center shrink-0 ${isUser ? 'bg-blue-600' : 'bg-slate-700'}`}>
        {isUser ? <User className="w-5 h-5 text-white" /> : <Bot className="w-5 h-5 text-blue-400" />}
      </div>
      <div className={`max-w-[80%] rounded-2xl px-5 py-3 ${isUser ? 'bg-blue-600 text-white rounded-tr-none' : 'bg-slate-800 text-slate-200 rounded-tl-none border border-slate-700'}`}>
        <p className="whitespace-pre-wrap">{msg.content}</p>
        
        {!isUser && msg.context && msg.context.length > 0 && (
          <div className="mt-3 pt-3 border-t border-slate-700">
            <p className="text-xs text-slate-400 flex items-center gap-1 mb-2">
              <Database className="w-3 h-3" /> Grounded in context:
            </p>
            <div className="flex flex-wrap gap-2">
              {msg.context.map((c, i) => (
                <span key={i} className="text-[10px] bg-slate-900 px-2 py-1 rounded text-slate-300">
                  {c.filename} ({c.category})
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default function ChatWindow({ onWorkflowStep }) {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: "Hello! I am the Orchestrator Agent. You can upload documents above or ask me questions right here. If you ask about uploaded documents, I will retrieve context to answer you." }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMsg = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
    setIsLoading(true);

    try {
      onWorkflowStep('querying');
      // Simulate slightly longer RAG flow for visual effect
      setTimeout(() => onWorkflowStep('rag'), 800);
      setTimeout(() => onWorkflowStep('generating'), 1600);

      const response = await chatWithOrchestrator(userMsg, 'session-1');
      
      onWorkflowStep('done');
      
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        content: response.reply,
        context: response.contextUsed
      }]);
    } catch (error) {
      console.error(error);
      setMessages(prev => [...prev, { role: 'assistant', content: "Sorry, I encountered an error connecting to the backend or NVIDIA API." }]);
      onWorkflowStep('idle');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-slate-900/50 rounded-2xl border border-slate-800 flex flex-col h-[500px]">
      <div className="p-4 border-b border-slate-800 bg-slate-800/30 rounded-t-2xl">
        <h2 className="font-semibold flex items-center gap-2">
          <Bot className="w-5 h-5 text-blue-400" />
          Orchestrator Chat
        </h2>
      </div>
      
      <div className="flex-1 overflow-y-auto p-6 scroll-smooth">
        {messages.map((msg, idx) => (
          <Message key={idx} msg={msg} />
        ))}
        {isLoading && (
          <div className="flex gap-4 mb-6">
            <div className="w-10 h-10 rounded-full flex items-center justify-center shrink-0 bg-slate-700">
              <Bot className="w-5 h-5 text-blue-400 animate-pulse" />
            </div>
            <div className="bg-slate-800 rounded-2xl rounded-tl-none px-5 py-3 border border-slate-700">
              <span className="flex gap-1">
                <span className="w-2 h-2 bg-slate-500 rounded-full animate-bounce"></span>
                <span className="w-2 h-2 bg-slate-500 rounded-full animate-bounce delay-100"></span>
                <span className="w-2 h-2 bg-slate-500 rounded-full animate-bounce delay-200"></span>
              </span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="p-4 bg-slate-800/30 border-t border-slate-800 rounded-b-2xl">
        <form onSubmit={handleSubmit} className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about your documents..."
            className="flex-1 bg-slate-800 border border-slate-700 rounded-xl px-4 py-3 outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition-all text-white placeholder-slate-400"
            disabled={isLoading}
          />
          <button 
            type="submit"
            disabled={isLoading || !input.trim()}
            className="bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed text-white px-4 py-3 rounded-xl transition-colors flex items-center justify-center"
          >
            <Send className="w-5 h-5" />
          </button>
        </form>
      </div>
    </div>
  );
}
