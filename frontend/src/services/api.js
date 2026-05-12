import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 통계 데이터 조회 API
export const statisticsApi = {
  // 일별 통계 조회
  getDaily: async (date) => {
    const response = await api.get(`/api/statistics/daily/${date}`);
    return response.data;
  },
  
  // 시간별 통계 조회
  getHourly: async (date, hour) => {
    const response = await api.get('/api/statistics/hourly', {
      params: { date, hour }
    });
    return response.data;
  },
  
  // 기간별 통계 조회
  getRange: async (startDate, endDate, hour = null) => {
    const params = { start_date: startDate, end_date: endDate };
    if (hour) params.hour = hour;
    const response = await api.get('/api/statistics/range', { params });
    return response.data;
  },
  
  // 통계 요약
  getSummary: async () => {
    const response = await api.get('/api/statistics/summary');
    return response.data;
  },
};

// 예측 데이터 조회 API
export const predictionApi = {
  // 일별 예측 조회
  getDaily: async (date) => {
    const response = await api.get(`/api/prediction/daily/${date}`);
    return response.data;
  },
  
  // 시간별 예측 조회
  getHourly: async (date, hour) => {
    const response = await api.get('/api/prediction/hourly', {
      params: { date, hour }
    });
    return response.data;
  },
  
  // 기간별 예측 조회
  getRange: async (startDate, endDate, hour = null) => {
    const params = { start_date: startDate, end_date: endDate };
    if (hour) params.hour = hour;
    const response = await api.get('/api/prediction/range', { params });
    return response.data;
  },
  
  // 과거 데이터와 비교
  compare: async (date, hour) => {
    const response = await api.get('/api/prediction/compare', {
      params: { date, hour }
    });
    return response.data;
  },
};

// 통합 조회 API
export const dataApi = {
  // 통합 조회 (과거/미래 자동 판단)
  query: async (date, type = 'daily', hour = null) => {
    const params = { date, type };
    if (hour) params.hour = hour;
    const response = await api.get('/api/data/query', { params });
    return response.data;
  },
  
  // 데이터 로드
  loadData: async (excludeSubtotal = true) => {
    const response = await api.post('/api/data/load', null, {
      params: { exclude_subtotal: excludeSubtotal }
    });
    return response.data;
  },
  
  // 로드 상태 확인
  getStatus: async () => {
    const response = await api.get('/api/data/status');
    return response.data;
  },
  
  // 데이터 요약
  getSummary: async () => {
    const response = await api.get('/api/data/summary');
    return response.data;
  },
};

export default api;
