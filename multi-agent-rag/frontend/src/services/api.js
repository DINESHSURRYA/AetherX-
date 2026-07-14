import axios from 'axios';

const API_BASE_URL = 'http://localhost:3001/api';

export const uploadDocument = async (file, onProgress) => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    onUploadProgress: (progressEvent) => {
      const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
      if (onProgress) onProgress(percentCompleted);
    }
  });

  return response.data;
};

export const chatWithOrchestrator = async (message, sessionId) => {
  const response = await axios.post(`${API_BASE_URL}/chat`, {
    message,
    sessionId
  });
  
  return response.data;
};
