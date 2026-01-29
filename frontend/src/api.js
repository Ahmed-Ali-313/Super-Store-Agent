const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'; // Default to 8000 if not set
const REQUEST_TIMEOUT = 30000; // 30 second timeout

const getAuthHeaders = () => {
  const token = localStorage.getItem('token');
  const headers = {
    'Content-Type': 'application/json',
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
};

// Helper function to add timeout to fetch
const fetchWithTimeout = (url, options, timeout = REQUEST_TIMEOUT) => {
  return Promise.race([
    fetch(url, options),
    new Promise((_, reject) =>
      setTimeout(() => reject(new Error('Request timeout')), timeout)
    )
  ]);
};

export const callCustomerApi = async (endpoint, method = 'GET', data = null) => {
  const url = `${BASE_URL}${endpoint}`;
  const headers = getAuthHeaders();

  const config = {
    method,
    headers,
  };

  if (data) {
    config.body = JSON.stringify(data);
  }

  try {
    const response = await fetchWithTimeout(url, config);
    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || errorData.error || `API Error: ${response.statusText}`);
    }
    return await response.json();
  } catch (error) {
    console.error(`Error calling customer API at ${endpoint}:`, error);
    throw error;
  }
};

export const deleteSession = async (sessionId) => {
  return callCustomerApi(`/api/chat/session/${sessionId}`, 'DELETE');
};

export const callAdminApi = async (endpoint, method = 'GET', data = null, isFileUpload = false) => {
  const url = `${BASE_URL}${endpoint}`;
  const headers = {};
  
  // Add auth header
  const token = localStorage.getItem('token');
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  if (!isFileUpload) {
    headers['Content-Type'] = 'application/json';
  }

  const config = {
    method,
    headers,
  };

  if (data) {
    config.body = isFileUpload ? data : JSON.stringify(data);
  }

  try {
    const response = await fetchWithTimeout(url, config);
    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || errorData.error || `API Error: ${response.statusText}`);
    }
    return await response.json();
  } catch (error) {
    console.error(`Error calling admin API at ${endpoint}:`, error);
    throw error;
  }
};

export const callAuthApi = async (endpoint, method = 'POST', data = null) => {
  const url = `${BASE_URL}${endpoint}`;
  const headers = {
    'Content-Type': 'application/json',
  };

  const config = {
    method,
    headers,
  };

  if (data) {
    config.body = JSON.stringify(data);
  }

  try {
    const response = await fetchWithTimeout(url, config);
    const responseData = await response.json();
    
    if (!response.ok) {
        throw new Error(responseData.detail || `Auth Error: ${response.statusText}`);
    }
    return responseData;
  } catch (error) {
    console.error(`Error calling auth API at ${endpoint}:`, error);
    throw error;
  }
};