import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { callAdminApi } from '../api';
import { useLoading } from '../context/LoadingContext';
import { useAuth } from '../context/AuthContext';
import VoiceInput from '../components/VoiceInput';
import { voiceAutocorrect } from '../utils/voiceAutocorrect';

function AdminChat() {
  const navigate = useNavigate();
  const chatEndRef = useRef(null);
  const fileInputRef = useRef(null);
  const { startLoading, stopLoading } = useLoading();
  const { logout, user } = useAuth();

  const [conversationHistory, setConversationHistory] = useState([
    { id: 1, sender: 'Admin', content: 'Welcome to inventory management agent. How can I help you today?', timestamp: new Date() },
  ]);
  const [currentMessage, setCurrentMessage] = useState('');
  const [conversationId, setConversationId] = useState(null);
  const [sessionsList, setSessionsList] = useState([]);
  const [activeView, setActiveView] = useState('chat'); // 'chat', 'history', 'users', 'reset'
  const [usersData, setUsersData] = useState(null);
  const [isTyping, setIsTyping] = useState(false);

  // Initialize session on mount
  useEffect(() => {
    const initSession = async () => {
      try {
        const response = await callAdminApi('/api/admin/new-session', 'POST', {});
        if (response.session_id) {
          setConversationId(response.session_id);
          // Load existing chat history for this session
          await loadSessionHistory(response.session_id);
        }
      } catch (error) {
        console.error('Failed to create session:', error);
        // Fallback to a numeric session ID
        setConversationId(1);
      }
    };
    
    if (!conversationId) {
      initSession();
    }
  }, [conversationId]);

  const loadSessionHistory = async (sessionId) => {
    try {
      const response = await callAdminApi(`/api/chat/history/${sessionId}`, 'GET');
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
      const response = await callAdminApi('/api/admin/new-session', 'POST', {});
      if (response.session_id) {
        setConversationId(response.session_id);
        setConversationHistory([
          { id: 1, sender: 'Admin', content: 'Welcome to inventory management agent. How can I help you today?', timestamp: new Date() },
        ]);
      }
    } catch (error) {
      console.error('Failed to create new session:', error);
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

    // Wait for session to be initialized
    if (!conversationId) {
      setIsTyping(false);
      setConversationHistory((prevHistory) => [
        ...prevHistory,
        {
          id: prevHistory.length + 1,
          sender: 'Agent',
          content: 'Initializing session...',
          timestamp: new Date(),
        },
      ]);
      return;
    }

    try {
      const response = await callAdminApi('/api/admin/chat/send', 'POST', {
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
      
      // Extract detailed error message
      let errorMessage = 'Command execution failed.';
      if (error.response?.data?.detail) {
        errorMessage = `Error: ${error.response.data.detail}`;
      } else if (error.message) {
        errorMessage = `Error: ${error.message}`;
      }
      
      setConversationHistory((prevHistory) => [
        ...prevHistory,
        {
          id: prevHistory.length + 1,
          sender: 'Agent',
          content: errorMessage,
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

  const handleResetClick = async (presetType = null) => {
    let resetType;
    let confirmMessage;
    
    if (presetType) {
      resetType = presetType;
      confirmMessage = `Type "yes" to confirm deleting ${presetType} accounts:`;
    } else {
      // Show options for reset type
      const resetOptions = `Choose reset option:
1. All accounts (customers + admins)
2. Only customer accounts
3. Only admin accounts
4. Cancel

Enter number (1-4):`;
      
      const choice = prompt(resetOptions);
      
      switch(choice) {
        case '1':
          resetType = 'all';
          confirmMessage = 'WARNING: This will DELETE ALL ACCOUNTS AND SESSIONS!\nType "yes" to confirm:';
          break;
        case '2':
          resetType = 'customers';
          confirmMessage = 'WARNING: This will DELETE ALL CUSTOMER ACCOUNTS!\nType "yes" to confirm:';
          break;
        case '3':
          resetType = 'admins';
          confirmMessage = 'WARNING: This will DELETE ALL ADMIN ACCOUNTS (including yours)!\nType "yes" to confirm:';
          break;
        case '4':
        default:
          return; // Cancelled
      }
    }
    
    const confirmation = prompt(confirmMessage);
    
    if (confirmation?.toLowerCase() === 'yes') {
      startLoading('Resetting System...');
      try {
        const response = await callAdminApi('/api/admin/reset', 'POST', { 
          reset_type: resetType,
          password: 'dummy' // Password verification removed, using JWT token instead
        });
        alert(`System Reset: ${response.message}`);
        if (resetType === 'all' || resetType === 'admins') {
          // If admins deleted, logout
          navigate('/login');
        } else {
          setConversationHistory([]);
          setConversationId(null);
          setActiveView('chat');
        }
      } catch (error) {
        alert(`Reset Failed: ${error.message}`);
      } finally {
        stopLoading();
      }
    }
  };

  const handleViewUsers = async () => {
    startLoading('Fetching registered users...');
    try {
      const response = await callAdminApi('/api/admin/users', 'GET');
      setUsersData(response);
      setActiveView('users');
    } catch (error) {
      alert(`Failed to fetch users: ${error.message}`);
    } finally {
      stopLoading();
    }
  };

  const handleCommandHistory = () => {
    setActiveView('history');
  };

  const handleResetView = () => {
    setActiveView('reset');
  };

  return (
    <div className="flex h-screen bg-chat-bg text-gray-100 font-sans">
      
      {/* Sidebar - Left */}
      <aside className="w-64 bg-sidebar-bg border-r border-gray-800 flex flex-col hidden md:flex">
        <div className="p-4 border-b border-gray-800">
           <h2 className="text-neon-purple font-bold text-xl tracking-wider">ADMIN PANEL</h2>
        </div>

        <div className="flex-1 overflow-y-auto px-2 py-4 space-y-2">
            <button 
                onClick={handleNewChat}
                className="w-full text-left px-4 py-3 rounded-xl bg-neon-purple/10 hover:bg-neon-purple/20 text-neon-purple border border-neon-purple/30 hover:border-neon-purple transition-all flex items-center gap-2"
            >
               ➕ New Chat
            </button>
            <div className="px-4 py-2 text-sm text-gray-500 uppercase tracking-wider font-medium">Actions</div>
            <button 
                onClick={handleCommandHistory}
                className="w-full text-left px-4 py-3 rounded-xl bg-gray-800/50 hover:bg-gray-800 text-gray-300 border border-transparent hover:border-gray-600 transition-all"
            >
               📜 Command History
            </button>
            <button 
                onClick={handleResetView}
                className="w-full text-left px-4 py-3 rounded-xl bg-red-900/10 hover:bg-red-900/30 text-red-400 border border-red-900/30 hover:border-red-500 transition-all flex items-center gap-2"
            >
               ⚠️ Reset System
            </button>
            <button 
                onClick={handleViewUsers}
                className="w-full text-left px-4 py-3 rounded-xl bg-blue-900/10 hover:bg-blue-900/30 text-blue-400 border border-blue-900/30 hover:border-blue-500 transition-all flex items-center gap-2"
            >
               👥 View Users
            </button>
        </div>

        <div className="p-4 border-t border-gray-800">
          <div className="flex items-center gap-3 px-2 mb-4">
             <div className="w-10 h-10 rounded-full bg-neon-purple/20 flex items-center justify-center text-neon-purple font-bold border border-neon-purple text-lg">
                 A
             </div>
             <div className="text-base truncate w-32 font-mono text-neon-purple">ADMINISTRATOR</div>
          </div>
          <button 
            onClick={handleLogout}
            className="w-full px-4 py-2 rounded-lg bg-gray-800 hover:bg-gray-700 text-gray-300 transition-colors text-base font-medium"
          >
            Log Out
          </button>
        </div>
      </aside>

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col relative">
        
        {/* Conditional Rendering Based on Active View */}
        {activeView === 'chat' && (
          <>
            {/* Mobile Header */}
            <div className="md:hidden p-4 bg-sidebar-bg border-b border-gray-800 flex justify-between items-center">
                <span className="font-bold text-neon-purple">ADMIN TERMINAL</span>
                <button onClick={handleLogout} className="text-base text-gray-400">Exit</button>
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
                    ? 'bg-neon-purple/20 text-neon-purple shadow-[0_0_10px_rgba(188,19,254,0.2)]' 
                    : 'bg-gray-700 text-gray-300'
                }`}>
                    {message.sender === 'User' ? '🛡️' : '💻'}
                </div>

                {/* Bubble */}
                <div
                  className={`px-6 py-4 rounded-2xl shadow-lg text-base md:text-lg leading-relaxed ${
                    message.sender === 'User'
                      ? 'bg-purple-900/50 border border-neon-purple text-purple-100 rounded-tr-sm shadow-[0_0_10px_rgba(188,19,254,0.1)]'
                      : 'bg-gray-800 border border-gray-700 text-gray-200 rounded-tl-sm'
                  }`}
                >
                  <p className="font-mono text-sm opacity-50 mb-1">{message.sender.toUpperCase()}</p>
                  {typeof message.content === 'string' ? (
                    <p className="whitespace-pre-wrap font-mono text-base">{message.content}</p>
                  ) : (
                    <pre className="bg-black p-3 rounded text-sm text-green-400 overflow-x-auto font-mono border border-gray-700">
                        {JSON.stringify(message.content, null, 2)}
                    </pre>
                  )}
                </div>
              </div>
            </div>
          ))}
          
          {/* Typing Indicator */}
          {isTyping && (
            <div className="flex w-full justify-start">
              <div className="flex max-w-[85%] md:max-w-[70%] gap-4 flex-row">
                <div className="w-8 h-8 md:w-10 md:h-10 rounded-xl flex-shrink-0 flex items-center justify-center bg-gray-700 text-gray-300">
                  💻
                </div>
                <div className="px-6 py-4 rounded-2xl shadow-lg bg-gray-800 border border-gray-700 text-gray-200 rounded-tl-sm flex items-center gap-1">
                  <div className="flex gap-1">
                    <span className="w-2 h-2 bg-neon-purple rounded-full animate-bounce" style={{animationDelay: '0ms'}}></span>
                    <span className="w-2 h-2 bg-neon-purple rounded-full animate-bounce" style={{animationDelay: '150ms'}}></span>
                    <span className="w-2 h-2 bg-neon-purple rounded-full animate-bounce" style={{animationDelay: '300ms'}}></span>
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
             <div className="relative flex items-end gap-2 bg-input-bg rounded-2xl border border-gray-700 shadow-lg focus-within:border-neon-purple focus-within:ring-1 focus-within:ring-neon-purple focus-within:shadow-glow-purple transition-all duration-300 p-2">
                <textarea
                    rows={1}
                    placeholder="Enter system command..."
                    value={currentMessage}
                    onChange={(e) => setCurrentMessage(e.target.value)}
                    onKeyDown={handleKeyDown}
                    className="w-full bg-transparent text-neon-purple placeholder-gray-500 p-3 max-h-48 focus:outline-none resize-none overflow-auto font-mono text-base"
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
                        const response = await callAdminApi('/api/admin/chat/send', 'POST', {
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
                        
                        // Extract detailed error message
                        let errorMessage = 'Command execution failed.';
                        if (error.response?.data?.detail) {
                          errorMessage = `Error: ${error.response.data.detail}`;
                        } else if (error.message) {
                          errorMessage = `Error: ${error.message}`;
                        }
                        
                        setConversationHistory((prev) => [...prev, {
                          id: prev.length + 1,
                          sender: 'Agent',
                          content: errorMessage,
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
                        ? 'bg-neon-purple text-white shadow-[0_0_10px_#bc13fe] hover:scale-105' 
                        : 'bg-gray-700 text-gray-500 cursor-not-allowed'
                    }`}
                >
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-5 h-5">
                      <path d="M3.478 2.405a.75.75 0 00-.926.94l2.432 7.905H13.5a.75.75 0 010 1.5H4.984l-2.432 7.905a.75.75 0 00.926.94 60.519 60.519 0 0018.445-8.986.75.75 0 000-1.218A60.517 60.517 0 003.478 2.405z" />
                    </svg>
                </button>
             </div>
          </div>
        </div>
        </>
        )}

        {/* Command History View */}
        {activeView === 'history' && (
          <div className="flex-1 flex flex-col bg-chat-bg">
            {/* Header with Back Button */}
            <div className="p-4 border-b border-gray-800 flex items-center gap-4">
              <button 
                onClick={() => setActiveView('chat')}
                className="p-2 rounded-lg bg-gray-800 hover:bg-gray-700 transition-colors"
              >
                ← Back
              </button>
              <h2 className="text-xl font-bold text-neon-purple">📜 Command History</h2>
            </div>
            
            {/* History Content */}
            <div className="flex-1 overflow-y-auto p-8">
              <div className="max-w-4xl mx-auto bg-gray-800/50 rounded-xl p-6 border border-gray-700">
                <h3 className="text-lg font-semibold mb-4 text-gray-300">Executed Commands</h3>
                {conversationHistory.filter(msg => msg.sender === 'User').length > 0 ? (
                  <div className="space-y-3">
                    {conversationHistory.filter(msg => msg.sender === 'User').map((msg, index) => (
                      <div key={index} className="p-4 bg-gray-900/50 rounded-lg border border-gray-700">
                        <div className="text-base text-gray-500 mb-1">Command #{index + 1}</div>
                        <div className="text-white font-mono">{msg.content}</div>
                        <div className="text-sm text-gray-600 mt-2">{msg.timestamp.toLocaleString()}</div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center text-gray-500 py-8">No commands executed yet.</div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* View Users View */}
        {activeView === 'users' && (
          <div className="flex-1 flex flex-col bg-chat-bg">
            {/* Header with Back Button */}
            <div className="p-4 border-b border-gray-800 flex items-center gap-4">
              <button 
                onClick={() => setActiveView('chat')}
                className="p-2 rounded-lg bg-gray-800 hover:bg-gray-700 transition-colors"
              >
                ← Back
              </button>
              <h2 className="text-xl font-bold text-blue-400">👥 Registered Users</h2>
            </div>
            
            {/* Users Content */}
            <div className="flex-1 overflow-y-auto p-8">
              <div className="max-w-4xl mx-auto">
                {usersData && usersData.users && usersData.users.length > 0 ? (
                  <>
                    <div className="mb-6 p-4 bg-blue-900/20 border border-blue-800 rounded-lg">
                      <div className="text-2xl font-bold text-blue-400">Total Users: {usersData.total}</div>
                    </div>
                    <div className="grid gap-4">
                      {usersData.users.map((user, index) => (
                        <div key={user.user_id} className="p-6 bg-gray-800/50 rounded-xl border border-gray-700 hover:border-gray-600 transition-colors">
                          <div className="flex items-start justify-between">
                            <div className="flex-1">
                              <div className="flex items-center gap-3 mb-2">
                                <span className="text-2xl">{user.role === 'admin' ? '🔐' : '👤'}</span>
                                <div>
                                  <div className="font-bold text-lg text-white">{user.name}</div>
                                  <div className="text-base text-gray-400">{user.role.toUpperCase()}</div>
                                </div>
                              </div>
                              <div className="mt-3 space-y-1 text-base">
                                <div className="text-gray-400">User ID: <span className="text-gray-300 font-mono">{user.user_id}</span></div>
                                <div className="text-gray-400">Email: <span className="text-gray-300">{user.email && user.email !== 'N/A' ? user.email : 'N/A'}</span></div>
                                <div className="text-gray-400">Registered: <span className="text-gray-300">{new Date(user.created_at).toLocaleString()}</span></div>
                              </div>
                            </div>
                            <div className="text-gray-600 font-bold text-xl">#{index + 1}</div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </>
                ) : (
                  <div className="text-center text-gray-500 py-8">No users registered yet.</div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Reset System View */}
        {activeView === 'reset' && (
          <div className="flex-1 flex flex-col bg-chat-bg">
            {/* Header with Back Button */}
            <div className="p-4 border-b border-gray-800 flex items-center gap-4">
              <button 
                onClick={() => setActiveView('chat')}
                className="p-2 rounded-lg bg-gray-800 hover:bg-gray-700 transition-colors"
              >
                ← Back
              </button>
              <h2 className="text-xl font-bold text-red-400">⚠️ Reset System</h2>
            </div>
            
            {/* Reset Content */}
            <div className="flex-1 overflow-y-auto p-8">
              <div className="max-w-2xl mx-auto">
                <div className="bg-red-900/20 border border-red-800 rounded-xl p-6 mb-6">
                  <h3 className="text-xl font-bold text-red-400 mb-2">⚠️ Warning</h3>
                  <p className="text-gray-300">This action will permanently delete data from the database. Please choose carefully.</p>
                </div>
                
                <div className="space-y-4">
                  <button 
                    onClick={() => handleResetClick()}
                    className="w-full p-6 bg-red-900/10 hover:bg-red-900/30 border border-red-900/30 hover:border-red-500 rounded-xl transition-all text-left"
                  >
                    <div className="flex items-center gap-3 mb-2">
                      <span className="text-2xl">🗑️</span>
                      <div className="font-bold text-lg text-red-400">Delete All Accounts</div>
                    </div>
                    <div className="text-base text-gray-400 ml-11">Remove all customers and admin accounts from the system</div>
                  </button>
                  
                  <button 
                    onClick={() => { 
                      const confirmation = prompt('Type "yes" to confirm deleting all CUSTOMER accounts:');
                      if (confirmation?.toLowerCase() === 'yes') {
                        handleResetClick('customers');
                      }
                    }}
                    className="w-full p-6 bg-orange-900/10 hover:bg-orange-900/30 border border-orange-900/30 hover:border-orange-500 rounded-xl transition-all text-left"
                  >
                    <div className="flex items-center gap-3 mb-2">
                      <span className="text-2xl">👤</span>
                      <div className="font-bold text-lg text-orange-400">Delete Customer Accounts Only</div>
                    </div>
                    <div className="text-base text-gray-400 ml-11">Remove only customer accounts, keep admin accounts</div>
                  </button>
                  
                  <button 
                    onClick={() => { 
                      const confirmation = prompt('WARNING: Type "yes" to confirm deleting all ADMIN accounts:');
                      if (confirmation?.toLowerCase() === 'yes') {
                        handleResetClick('admins');
                      }
                    }}
                    className="w-full p-6 bg-yellow-900/10 hover:bg-yellow-900/30 border border-yellow-900/30 hover:border-yellow-500 rounded-xl transition-all text-left"
                  >
                    <div className="flex items-center gap-3 mb-2">
                      <span className="text-2xl">🔐</span>
                      <div className="font-bold text-lg text-yellow-400">Delete Admin Accounts Only</div>
                    </div>
                    <div className="text-base text-gray-400 ml-11">Remove only admin accounts, keep customer accounts</div>
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

      </main>
    </div>
  );
}

export default AdminChat;
