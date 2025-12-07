const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'; // Default to 8000 if not set

export const callCustomerApi = async (endpoint, method = 'GET', data = null) => {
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
    const response = await fetch(url, config);
    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.error || `API Error: ${response.statusText}`);
    }
    return await response.json();
  } catch (error) {
    console.error(`Error calling customer API at ${endpoint}:`, error);
    throw error;
  }
};

export const callAdminApi = async (endpoint, method = 'GET', data = null, isFileUpload = false) => {
  const url = `${BASE_URL}${endpoint}`;
  const headers = {};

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
    const response = await fetch(url, config);
    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.error || `API Error: ${response.statusText}`);
    }
    return await response.json();
  } catch (error) {
    console.error(`Error calling admin API at ${endpoint}:`, error);
    throw error;
  }
};

