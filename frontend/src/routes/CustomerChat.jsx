import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { callCustomerApi } from '../api';
import { useLoading } from '../context/LoadingContext'; // Import useLoading

function CustomerChat() {
  const navigate = useNavigate();
  const chatHistoryRef = useRef(null);
  const { startLoading, stopLoading } = useLoading(); // Use the loading hook

  const [conversationHistory, setConversationHistory] = useState([
    { id: 1, sender: 'Agent', content: 'Hello! How can I help you today?', timestamp: new Date() },
    { id: 2, sender: 'User', content: 'I need to find a new laptop.', timestamp: new Date() },
    { id: 3, sender: 'Agent', content: 'Sure, what kind of laptop are you looking for?', timestamp: new Date() },
    {
      id: 4,
      sender: 'Agent',
      content: {
        type: 'product',
        data: {
          productId: 'LAT001',
          name: 'SuperLaptop X1',
          availability: 'In Stock',
          location: 'Aisle 12, Shelf B',
          details: { price: '$1200', brand: 'TechCo', processor: 'i7' },
        },
      },
      timestamp: new Date(),
    },
  ]);
  const [currentMessage, setCurrentMessage] = useState('');
  const [conversationId, setConversationId] = useState(null); // New state for conversationId
  const [userId, setUserId] = useState('temp_customer_id'); // Temporary userId for API calls


  const handleBackToHome = () => {
    navigate('/');
  };

  const handleSendMessage = async () => { // Make handleSendMessage async
    if (currentMessage.trim() === '') return;

    const userMessage = {
      id: conversationHistory.length + 1,
      sender: 'User',
      content: currentMessage,
      timestamp: new Date(),
    };

    setConversationHistory((prevHistory) => [...prevHistory, userMessage]);
    setCurrentMessage('');

    startLoading('Sending message...'); // Start loading

    try {
      const payload = { message: userMessage.content };
      if (conversationId) {
        payload.conversationId = conversationId;
      }
      const response = await callCustomerApi('/api/customer/chat', 'POST', payload);

      if (response.conversationId && !conversationId) {
        setConversationId(response.conversationId);
      }

      const agentMessage = {
        id: conversationHistory.length + 2, // Assuming agent message comes right after user's
        sender: 'Agent',
        content: response.response, // Agent's response from API
        timestamp: new Date(),
      };
      setConversationHistory((prevHistory) => [...prevHistory, agentMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      // Optionally add an error message to the chat or display a notification
      setConversationHistory((prevHistory) => [
        ...prevHistory,
        {
          id: prevHistory.length + 1,
          sender: 'Agent',
          content: 'Error: Could not get a response from the agent.',
          timestamp: new Date(),
          isError: true,
        },
      ]);
    } finally {
      stopLoading(); // Stop loading
    }
  };

  const handleKeyDown = (event) => {
    if (event.key === 'Enter') {
      handleSendMessage();
    }
  };

  const handleHistoryClick = async () => { // Make async
    console.log('Fetching history for userId:', userId);
    startLoading('Fetching history...'); // Start loading
    try {
      const response = await callCustomerApi(`/api/customer/history/${userId}`);
      console.log('Fetched history:', response);
      // Assuming response is an array of conversations, each with a messages array
      if (response && Array.isArray(response) && response.length > 0) {
        // For simplicity, let's just take messages from the first conversation
        // In a real app, you'd have UI to select a conversation
        const fetchedMessages = response[0].messages.map(msg => ({
            id: msg.id || (new Date()).getTime(), // Ensure unique ID
            sender: msg.sender,
            content: msg.content,
            timestamp: new Date(msg.timestamp)
        }));
        setConversationHistory((prevHistory) => {
            // Filter out already existing messages if needed, or clear and replace
            const newMessages = fetchedMessages.filter(
                (fm) => !prevHistory.some((pm) => pm.id === fm.id)
            );
            return [...prevHistory, ...newMessages].sort((a, b) => a.timestamp - b.timestamp);
        });
        alert('History fetched and merged!');
      } else {
          alert('No history found for this user.');
      }
    } catch (error) {
      console.error('Error fetching history:', error);
      alert('Error fetching history!');
    } finally {
      stopLoading(); // Stop loading
    }
  };

  // Scroll to bottom of chat history on new messages
  useEffect(() => {
    if (chatHistoryRef.current) {
      chatHistoryRef.current.scrollTop = chatHistoryRef.current.scrollHeight;
    }
  }, [conversationHistory]);

  return (
    <div className="flex flex-col h-screen bg-gray-100 dark:bg-gray-900 text-gray-900 dark:text-gray-100">
      {/* Header */}
      <header className="flex items-center justify-between p-4 bg-blue-600 text-white shadow-md">
        <h1 className="text-xl font-semibold">Customer Chat</h1>
        <button
          onClick={handleBackToHome}
          className="px-4 py-2 bg-blue-700 hover:bg-blue-800 rounded-lg transition duration-150 ease-in-out"
        >
          Back to Home
        </button>
      </header>

      {/* Main Chat Area */}
      <main className="flex-1 p-4 overflow-y-auto">
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-4 h-full flex flex-col">
          {/* Chat History Display */}
          <div ref={chatHistoryRef} className="flex-1 overflow-y-auto p-2 space-y-4">
            {conversationHistory.map((message) => (
              <div
                key={message.id}
                className={`flex ${
                  message.sender === 'User' ? 'justify-end' : 'justify-start'
                }`}
              >
                <div
                  className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg shadow ${
                    message.sender === 'User'
                      ? 'bg-blue-500 text-white'
                      : 'bg-gray-300 text-gray-800 dark:bg-gray-700 dark:text-gray-100'
                  }`}
                >
                  <p className="font-medium">{message.sender}</p>
                  {typeof message.content === 'string' ? (
                    <p>{message.content}</p>
                  ) : (
                    message.content.type === 'product' && (
                      <div className="bg-white dark:bg-gray-600 rounded-md p-2 mt-2">
                        <p className="font-semibold text-gray-900 dark:text-gray-100">{message.content.data.name}</p>
                        <p className="text-sm text-gray-700 dark:text-gray-300">
                          Availability: {message.content.data.availability}
                        </p>
                        <p className="text-sm text-gray-700 dark:text-gray-300">
                          Location: {message.content.data.location}
                        </p>
                        {message.content.data.details && (
                          <div className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                            {Object.entries(message.content.data.details).map(([key, value]) => (
                              <p key={key}>{key}: {value}</p>
                            ))}
                          </div>
                        )}
                      </div>
                    )
                  )}
                  <span className="text-xs opacity-75">
                    {new Date(message.timestamp).toLocaleTimeString()}
                  </span>
                </div>
              </div>
            ))}
          </div>

          {/* Chat Input and History Button */}
          <div className="flex items-center space-x-2 mt-4">
            <input
              type="text"
              placeholder="Type your message..."
              value={currentMessage}
              onChange={(e) => setCurrentMessage(e.target.value)}
              onKeyDown={handleKeyDown}
              className="flex-1 p-2 border border-gray-300 dark:border-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-gray-50 dark:bg-gray-700 text-gray-900 dark:text-gray-100"
            />
            <button
              onClick={handleSendMessage}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg shadow-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-75 transition duration-150 ease-in-out"
            >
              Send
            </button>
            <button
              onClick={handleHistoryClick} // Add onClick handler
              className="px-4 py-2 bg-gray-600 text-white rounded-lg shadow-md hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-opacity-75 transition duration-150 ease-in-out"
            >
              History
            </button>
          </div>
        </div>
      </main>
    </div>
  );
}

export default CustomerChat;
