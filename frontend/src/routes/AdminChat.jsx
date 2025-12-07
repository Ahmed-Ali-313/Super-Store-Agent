import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { callAdminApi } from '../api';
import { useLoading } from '../context/LoadingContext'; // Import useLoading

function AdminChat() {
  const navigate = useNavigate();
  const chatHistoryRef = useRef(null);
  const fileInputRef = useRef(null); // New ref for file input
  const { startLoading, stopLoading } = useLoading(); // Use the loading hook

  const [conversationHistory, setConversationHistory] = useState([
    { id: 1, sender: 'Admin', content: 'Hello Admin! How can I assist you?', timestamp: new Date() },
    { id: 2, sender: 'User', content: 'Show product inventory for laptops.', timestamp: new Date() },
    {
      id: 3,
      sender: 'Agent',
      content: {
        type: 'product_summary',
        data: {
          category: 'Laptops',
          total_stock: 150,
          items: [
            { name: 'SuperLaptop X1', stock: 50 },
            { name: 'GamingBook Pro', stock: 75 },
            { name: 'UltraThin Air', stock: 25 },
          ],
        },
      },
      timestamp: new Date(),
    },
  ]);
  const [currentMessage, setCurrentMessage] = useState('');
  const [conversationId, setConversationId] = useState(null); // New state for conversationId
  const [adminId, setAdminId] = useState('temp_admin_id'); // Temporary adminId for API calls

  const handleBackToHome = () => {
    navigate('/');
  };

  const handleSendMessage = async () => { // Make handleSendMessage async
    if (currentMessage.trim() === '') return;

    const userMessage = {
      id: conversationHistory.length + 1,
      sender: 'User', // For admin chat, 'User' refers to the admin typing
      content: currentMessage,
      timestamp: new Date(),
    };

    setConversationHistory((prevHistory) => [...prevHistory, userMessage]);
    setCurrentMessage('');

    startLoading('Sending admin message...'); // Start loading

    try {
      const payload = { message: userMessage.content };
      if (conversationId) {
        payload.conversationId = conversationId;
      }
      const response = await callAdminApi('/api/admin/chat', 'POST', payload);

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

  const handleUploadClick = () => {
    fileInputRef.current.click(); // Trigger click on hidden file input
  };

  const handleFileChange = async (event) => { // Make async
    const file = event.target.files[0];
    if (file) {
      console.log('Selected file:', file.name, file);
      const formData = new FormData();
      formData.append('file', file);

      startLoading('Uploading file...'); // Start loading

      try {
        const response = await callAdminApi('/api/admin/upload', 'POST', formData, true); // true for isFileUpload
        alert(`File uploaded successfully: ${response.message}`);
        // Optionally add a message to chat history confirming upload
      } catch (error) {
        console.error('Error uploading file:', error);
        alert(`Error uploading file: ${error.message}`);
      } finally {
        stopLoading(); // Stop loading
      }
    }
  };

  const handleHistoryClick = async () => { // Make async
    console.log('Fetching admin history for adminId:', adminId);
    startLoading('Fetching admin history...'); // Start loading
    try {
      const response = await callAdminApi(`/api/admin/history/${adminId}`);
      console.log('Fetched admin history:', response);
      if (response && Array.isArray(response) && response.length > 0) {
        const fetchedMessages = response[0].messages.map(msg => ({
            id: msg.id || (new Date()).getTime(), // Ensure unique ID
            sender: msg.sender,
            content: msg.content,
            timestamp: new Date(msg.timestamp)
        }));
        setConversationHistory((prevHistory) => {
            const newMessages = fetchedMessages.filter(
                (fm) => !prevHistory.some((pm) => pm.id === fm.id)
            );
            return [...prevHistory, ...newMessages].sort((a, b) => a.timestamp - b.timestamp);
        });
        alert('Admin history fetched and merged!');
      } else {
          alert('No admin history found for this adminId.');
      }
    } catch (error) {
      console.error('Error fetching admin history:', error);
      alert('Error fetching admin history!');
    } finally {
      stopLoading(); // Stop loading
    }
  };

  const handleResetClick = async () => { // Make async
    if (window.confirm('Are you sure you want to reset all data? This action cannot be undone.')) {
      console.log('Admin Reset button clicked - calling data reset API.');
      startLoading('Resetting data...'); // Start loading
      try {
        const response = await callAdminApi('/api/admin/reset', 'POST', { confirm: true });
        alert(`Data reset successful: ${response.message}`);
        setConversationHistory([]); // Clear chat history on successful reset
        setConversationId(null); // Reset conversation ID
      } catch (error) {
        console.error('Error resetting data:', error);
        alert(`Error resetting data: ${error.message}`);
      } finally {
        stopLoading(); // Stop loading
      }
    }
  };

  // Scroll to bottom of chat history on new messages
  useEffect(() => {
    if (chatHistoryRef.current) {
      chatHistoryRef.current.scrollTop = chatHistoryRef.current.scrollHeight;
    }
  }, [conversationHistory]);
}

export default AdminChat;



