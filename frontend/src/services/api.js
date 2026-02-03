import axios from 'axios';

const API = axios.create({
  baseURL: 'http://localhost:5000/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
API.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
API.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

// API methods
export const companiesAPI = {
  getAll: () => API.get('/companies'),
  search: (query) => API.get(`/companies/search?q=${query}`),
  getById: (id) => API.get(`/companies/${id}`),
};

export const articlesAPI = {
  getAll: (params = {}) => {
    const queryParams = new URLSearchParams(params).toString();
    return API.get(`/articles?${queryParams}`);
  },
  getById: (id) => API.get(`/articles/${id}`),
};

export const analysisAPI = {
  analyzeSentiment: (text) => API.post('/analysis/sentiment', { text }),
  categorizeESG: (text) => API.post('/analysis/categorize', { text }),
};

export const dashboardAPI = {
  getOverview: () => API.get('/dashboard/overview'),
  getCompanyDashboard: (companyName) => API.get(`/dashboard/${companyName}`),
  getAlerts: () => API.get('/alerts'),
};

export const watchlistAPI = {
  get: () => API.get('/watchlist'),
  add: (companyId) => API.post('/watchlist', { company_id: companyId }),
  remove: (companyId) => API.delete(`/watchlist/${companyId}`),
};

export default API;
