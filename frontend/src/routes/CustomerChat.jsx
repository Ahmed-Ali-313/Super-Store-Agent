import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { callCustomerApi } from '../api';
import { useLoading } from '../context/LoadingContext';
import { useAuth } from '../context/AuthContext';
import VoiceInput from '../components/VoiceInput';
import { voiceAutocorrect } from '../utils/voiceAutocorrect';

function CustomerChat() {
  const navigate = useNavigate();
  const chatEndRef = useRef(null);
  const { startLoading, stopLoading } = useLoading();
  const { logout, user } = useAuth();

  const [conversationHistory, setConversationHistory] = useState([
    { 
      id: 1, 
      sender: 'Agent', 
      content: `Welcome to Super Mart Customer Agent. How can I help you today?`, 
      timestamp: new Date() 
    },
  ]);
  const [currentMessage, setCurrentMessage] = useState('');
  const [conversationId, setConversationId] = useState(null);
  const [sessionsList, setSessionsList] = useState([]);
  const [isTyping, setIsTyping] = useState(false);

  useEffect(() => {
    // Create a new session on mount and load history
    const initSession = async () => {
        try {
            const response = await callCustomerApi('/api/chat/new-session', 'POST');
            if (response.success && response.session_id) {
                setConversationId(response.session_id);
                // Load existing chat history for this session
                await loadSessionHistory(response.session_id);
                // Load all user sessions for sidebar
                await loadUserSessions();
            }
        } catch (error) {
            console.error("Failed to init session:", error);
        }
    };
    initSession();
  }, []);

  const loadUserSessions = async () => {
    try {
      const response = await callCustomerApi('/api/chat/sessions', 'GET');
      if (response.sessions) {
        setSessionsList(response.sessions);
      }
    } catch (error) {
      console.error('Failed to load user sessions:', error);
    }
  };

  const loadSessionHistory = async (sessionId) => {
    try {
      const response = await callCustomerApi(`/api/chat/history/${sessionId}`, 'GET');
      if (response.history && response.history.length > 0) {
        // Convert backend history to frontend format
        const formattedHistory = response.history.map((msg, index) => ({
          id: index + 1,
          sender: msg.role === 'user' ? 'User' : 'Agent',
          content: msg.content,
          timestamp: new Date()
        }));
        setConversationHistory(formattedHistory);
      }
    } catch (error) {
      console.error('Failed to load session history:', error);
    }
  };

  const handleNewChat = async () => {
    try {
      const response = await callCustomerApi('/api/chat/new-session', 'POST');
      if (response.success && response.session_id) {
        setConversationId(response.session_id);
        setConversationHistory([
          { 
            id: 1, 
            sender: 'Agent', 
            content: `Welcome to Super Mart Customer Agent. How can I help you today?`, 
            timestamp: new Date() 
          },
        ]);
        // Refresh sessions list
        await loadUserSessions();
      }
    } catch (error) {
      console.error('Failed to create new session:', error);
    }
  };

  const handleLoadSession = async (sessionId) => {
    setConversationId(sessionId);
    await loadSessionHistory(sessionId);
  };

  const handleDeleteSession = async (sessionId, event) => {
    event.stopPropagation(); // Prevent triggering handleLoadSession
    
    if (!confirm('Are you sure you want to delete this chat?')) {
      return;
    }

    try {
      const { deleteSession } = await import('../api');
      await deleteSession(sessionId);
      
      // If deleted session was active, create new one
      if (sessionId === conversationId) {
        await handleNewChat();
      }
      
      // Refresh sessions list
      await loadUserSessions();
    } catch (error) {
      console.error('Failed to delete session:', error);
      alert('Failed to delete chat. Please try again.');
    }
  };

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [conversationHistory]);

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const handleSendMessage = async () => {
    if (currentMessage.trim() === '') return;

    const userMessage = {
      id: conversationHistory.length + 1,
      sender: 'User',
      content: currentMessage,
      timestamp: new Date(),
    };

    setConversationHistory((prevHistory) => [...prevHistory, userMessage]);
    setCurrentMessage('');
    setIsTyping(true);

    // Optimistic UI updates - no global full-screen loader for chat
    // startLoading('Thinking...'); 

    try {
      if (!conversationId) {
          throw new Error("Session not initialized");
      }
      
      const response = await callCustomerApi('/api/chat/send', 'POST', {
        session_id: conversationId,
        message: userMessage.content
      });

      const agentMessage = {
        id: conversationHistory.length + 2,
        sender: 'Agent',
        content: response.response,
        timestamp: new Date(),
      };
      setIsTyping(false);
      setConversationHistory((prevHistory) => [...prevHistory, agentMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      setIsTyping(false);
      setConversationHistory((prevHistory) => [
        ...prevHistory,
        {
          id: prevHistory.length + 1,
          sender: 'Agent',
          content: 'Sorry, I encountered an error connecting to the server.',
          timestamp: new Date(),
          isError: true,
        },
      ]);
    }
  };

  const handleKeyDown = (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="flex h-screen bg-chat-bg text-gray-100 font-sans">
      
      {/* Sidebar - Left */}
      <aside className="w-64 bg-sidebar-bg border-r border-gray-800 flex flex-col hidden md:flex">
        <div className="p-4">
          <button 
            onClick={handleNewChat}
            className="w-full flex items-center gap-3 px-4 py-3 rounded-xl border border-gray-700 hover:bg-gray-800 transition-colors text-neon-blue shadow-glow-blue text-base font-medium"
          >
            <span className="text-2xl">+</span> New Chat
          </button>
        </div>

        <div className="flex-1 overflow-y-auto px-2">
            <div className="px-2 py-2 text-sm font-semibold text-gray-500 uppercase tracking-wider">History</div>
            {sessionsList.length === 0 ? (
              <div className="px-4 py-3 text-gray-500 text-sm text-center">No chat history yet</div>
            ) : (
              sessionsList.map((session) => (
                <div 
                  key={session.session_id}
                  className={`group relative w-full text-left px-4 py-3 rounded-lg hover:bg-gray-800 text-gray-300 text-base transition-colors ${
                    session.session_id === conversationId ? 'bg-gray-800 border-l-2 border-neon-blue' : ''
                  }`}
                >
                  <button 
                    onClick={() => handleLoadSession(session.session_id)}
                    className="w-full text-left truncate pr-8"
                  >
                    {session.preview}
                  </button>
                  <button
                    onClick={(e) => handleDeleteSession(session.session_id, e)}
                    className="absolute right-2 top-1/2 -translate-y-1/2 p-2 rounded-lg opacity-0 group-hover:opacity-100 hover:bg-red-900/30 hover:text-red-400 transition-all"
                    title="Delete chat"
                  >
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" className="w-4 h-4">
                      <path fillRule="evenodd" d="M8.75 1A2.75 2.75 0 006 3.75v.443c-.795.077-1.584.176-2.365.298a.75.75 0 10.23 1.482l.149-.022.841 10.518A2.75 2.75 0 007.596 19h4.807a2.75 2.75 0 002.742-2.53l.841-10.52.149.023a.75.75 0 00.23-1.482A41.03 41.03 0 0014 4.193V3.75A2.75 2.75 0 0011.25 1h-2.5zM10 4c.84 0 1.673.025 2.5.075V3.75c0-.69-.56-1.25-1.25-1.25h-2.5c-.69 0-1.25.56-1.25 1.25v.325C8.327 4.025 9.16 4 10 4zM8.58 7.72a.75.75 0 00-1.5.06l.3 7.5a.75.75 0 101.5-.06l-.3-7.5zm4.34.06a.75.75 0 10-1.5-.06l-.3 7.5a.75.75 0 101.5.06l.3-7.5z" clipRule="evenodd" />
                    </svg>
                  </button>
                </div>
              ))
            )}
        </div>

        <div className="p-4 border-t border-gray-800">
          <div className="flex items-center gap-3 px-2 mb-4">
             <div className="w-10 h-10 rounded-full bg-neon-blue/20 flex items-center justify-center text-neon-blue font-bold text-lg">
                 {user?.name?.[0]?.toUpperCase() || 'U'}
             </div>
             <div className="text-base truncate w-32">{user?.name || 'User'}</div>
          </div>
          <button 
            onClick={() => navigate('/categories')}
            className="w-full px-4 py-2 rounded-lg mb-2 bg-gray-800 hover:bg-neon-purple/20 text-gray-300 hover:text-neon-purple transition-colors text-base font-medium border border-gray-700 hover:border-neon-purple"
          >
            📂 Categories
          </button>
          <button 
            onClick={handleLogout}
            className="w-full px-4 py-2 rounded-lg bg-gray-800 hover:bg-red-900/30 text-gray-300 hover:text-red-400 transition-colors text-base font-medium"
          >
            Sign out
          </button>
        </div>
      </aside>

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col relative">
        {/* Mobile Header */}
        <div className="md:hidden p-4 bg-sidebar-bg border-b border-gray-800 flex justify-between items-center">
            <span className="font-bold text-neon-blue">SuperMart AI</span>
            <button onClick={handleLogout} className="text-sm text-gray-400">Exit</button>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 md:p-8 space-y-6">
          {conversationHistory.map((message) => (
            <div
              key={message.id}
              className={`flex w-full ${message.sender === 'User' ? 'justify-end' : 'justify-start'}`}
            >
              <div className={`flex max-w-[85%] md:max-w-[70%] gap-4 ${message.sender === 'User' ? 'flex-row-reverse' : 'flex-row'}`}>
                
                {/* Avatar */}
                <div className={`w-8 h-8 md:w-10 md:h-10 rounded-xl flex-shrink-0 flex items-center justify-center ${
                    message.sender === 'User' 
                    ? 'bg-neon-blue/20 text-neon-blue shadow-[0_0_10px_rgba(0,243,255,0.2)]' 
                    : 'bg-neon-green/20 text-neon-green shadow-[0_0_10px_rgba(10,255,10,0.2)]'
                }`}>
                    {message.sender === 'User' ? '👤' : '🤖'}
                </div>

                {/* Bubble */}
                <div
                  className={`px-6 py-4 rounded-2xl shadow-lg text-base md:text-lg leading-relaxed ${
                    message.sender === 'User'
                      ? 'bg-bubble-user text-white rounded-tr-sm shadow-[0_0_15px_rgba(37,99,235,0.2)]'
                      : 'bg-bubble-agent text-gray-100 rounded-tl-sm border border-gray-700'
                  }`}
                >
                  {typeof message.content === 'string' ? (
                    <p className="whitespace-pre-wrap">{message.content}</p>
                  ) : (
                    // Structured Data Render (e.g. Products)
                    message.content.type === 'product' && (
                      <div className="mt-2 p-3 bg-black/30 rounded-lg border border-gray-600">
                         <div className="flex justify-between items-center mb-2">
                            <h3 className="font-bold text-neon-blue">{message.content.data.name}</h3>
                            <span className="text-xs px-2 py-1 rounded bg-green-900 text-green-300">{message.content.data.availability}</span>
                         </div>
                         <div className="text-sm text-gray-300">
                             <p>Location: {message.content.data.location}</p>
                             <p>Price: {message.content.data.details.price}</p>
                         </div>
                      </div>
                    )
                  )}
                </div>
              </div>
            </div>
          ))}
          
          {/* Typing Indicator */}
          {isTyping && (
            <div className="flex w-full justify-start">
              <div className="flex max-w-[85%] md:max-w-[70%] gap-4 flex-row">
                <div className="w-8 h-8 md:w-10 md:h-10 rounded-xl flex-shrink-0 flex items-center justify-center bg-neon-green/20 text-neon-green shadow-[0_0_10px_rgba(10,255,10,0.2)]">
                  🤖
                </div>
                <div className="px-6 py-4 rounded-2xl shadow-lg bg-bubble-agent text-gray-100 rounded-tl-sm border border-gray-700 flex items-center gap-1">
                  <div className="flex gap-1">
                    <span className="w-2 h-2 bg-neon-green rounded-full animate-bounce" style={{animationDelay: '0ms'}}></span>
                    <span className="w-2 h-2 bg-neon-green rounded-full animate-bounce" style={{animationDelay: '150ms'}}></span>
                    <span className="w-2 h-2 bg-neon-green rounded-full animate-bounce" style={{animationDelay: '300ms'}}></span>
                  </div>
                </div>
              </div>
            </div>
          )}
          
          <div ref={chatEndRef} />
        </div>

        {/* Input Area */}
        <div className="p-4 md:p-6 bg-chat-bg/95 backdrop-blur border-t border-gray-800 sticky bottom-0 z-10">
          <div className="max-w-4xl mx-auto relative">
             <div className="relative flex items-end gap-2 bg-input-bg rounded-2xl border border-gray-700 shadow-lg focus-within:border-neon-blue focus-within:ring-1 focus-within:ring-neon-blue focus-within:shadow-glow-blue transition-all duration-300 p-2">
                <textarea
                    rows={1}
                    placeholder="Ask about products, stock, or prices..."
                    value={currentMessage}
                    onChange={(e) => setCurrentMessage(e.target.value)}
                    onKeyDown={handleKeyDown}
                    className="w-full bg-transparent text-white placeholder-gray-400 p-3 max-h-48 focus:outline-none resize-none overflow-auto text-base"
                    style={{ minHeight: '50px' }}
                />
                <VoiceInput
                  currentInputValue={currentMessage}
                  onTranscriptChange={(transcript) => setCurrentMessage(voiceAutocorrect(transcript))}
                  onStopListening={async () => {
                    // Use the current edited message from state (user may have edited it)
                    const messageToSend = currentMessage.trim();
                    if (messageToSend) {
                      // Directly send the message using current input value
                      const userMessage = {
                        id: conversationHistory.length + 1,
                        sender: 'User',
                        content: messageToSend,
                        timestamp: new Date(),
                      };
                      setConversationHistory((prev) => [...prev, userMessage]);
                      setCurrentMessage(''); // Clear immediately
                      setIsTyping(true);
                      
                      try {
                        const response = await callCustomerApi('/api/chat/send', 'POST', {
                          session_id: conversationId,
                          message: messageToSend
                        });
                        const agentMessage = {
                          id: conversationHistory.length + 2,
                          sender: 'Agent',
                          content: response.response,
                          timestamp: new Date(),
                        };
                        setIsTyping(false);
                        setConversationHistory((prev) => [...prev, agentMessage]);
                      } catch (error) {
                        console.error('Voice message error:', error);
                        setIsTyping(false);
                        setConversationHistory((prev) => [...prev, {
                          id: prev.length + 1,
                          sender: 'Agent',
                          content: 'Sorry, I encountered an error.',
                          timestamp: new Date(),
                          isError: true,
                        }]);
                      }
                    }
                  }}
                  disabled={isTyping}
                />
                <button
                    onClick={handleSendMessage}
                    disabled={!currentMessage.trim()}
                    className={`p-3 rounded-xl transition-all duration-200 ${
                        currentMessage.trim() 
                        ? 'bg-neon-blue text-black shadow-[0_0_10px_#00f3ff] hover:scale-105' 
                        : 'bg-gray-700 text-gray-500 cursor-not-allowed'
                    }`}
                >
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-5 h-5">
                      <path d="M3.478 2.405a.75.75 0 00-.926.94l2.432 7.905H13.5a.75.75 0 010 1.5H4.984l-2.432 7.905a.75.75 0 00.926.94 60.519 60.519 0 0018.445-8.986.75.75 0 000-1.218A60.517 60.517 0 003.478 2.405z" />
                    </svg>
                </button>
             </div>
             <p className="text-center text-sm text-gray-500 mt-3">SuperMart AI can make mistakes. Consider checking important information.</p>
          </div>
        </div>
      </main>
    </div>
  );
}

export default CustomerChat;
