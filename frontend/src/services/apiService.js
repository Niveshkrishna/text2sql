import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

class ApiService {
  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        console.log(`Making ${config.method?.toUpperCase()} request to ${config.url}`);
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => {
        return response.data;
      },
      (error) => {
        const message = error.response?.data?.detail || error.message || 'An error occurred';
        console.error('API Error:', message);
        throw new Error(message);
      }
    );
  }

  async queryDatabase(question) {
    try {
      const response = await this.client.post('/query', { question });
      return response;
    } catch (error) {
      throw error;
    }
  }

  async getDatabaseInfo() {
    try {
      const response = await this.client.get('/database/info');
      return response;
    } catch (error) {
      throw error;
    }
  }

  async getExampleQueries() {
    try {
      const response = await this.client.get('/examples');
      return response.examples || [];
    } catch (error) {
      console.warn('Failed to load example queries:', error);
      return [
        "Which department has the highest unresolved issues?",
        "What open issues exist in procurement?",
        "Show me unresolved issues older than 48 hours.",
        "Which workflows had the most audits?",
        "Why did Finance miss SLA in Q1?",
      ];
    }
  }

  async healthCheck() {
    try {
      const response = await this.client.get('/health');
      return response;
    } catch (error) {
      throw error;
    }
  }
}

export const apiService = new ApiService();
