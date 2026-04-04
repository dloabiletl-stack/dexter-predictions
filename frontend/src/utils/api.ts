import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';

const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

export const api = axios.create({
  baseURL: `${BACKEND_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use(async (config) => {
  const token = await AsyncStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authAPI = {
  register: (data: { email: string; password: string; name: string }) =>
    api.post('/auth/register', data),
  login: (data: { email: string; password: string }) =>
    api.post('/auth/login', data),
  getMe: () => api.get('/auth/me'),
};

export const matchesAPI = {
  getUpcoming: (params?: { league?: number; date?: string }) =>
    api.get('/matches/upcoming', { params }),
  getDetails: (fixtureId: number) =>
    api.get(`/matches/${fixtureId}`),
};

export const predictionsAPI = {
  generate: (data: { fixture_id: number; prediction_types: string[] }) =>
    api.post('/predictions/generate', data),
  getUserPredictions: () => api.get('/predictions/user'),
};

export const leaguesAPI = {
  getAll: () => api.get('/leagues'),
  getLeader: (leagueId: number) => api.get(`/leagues/${leagueId}/leader`),
  getAllLeaders: () => api.get('/leagues/leaders'),
};

export const subscriptionAPI = {
  create: () => api.post('/subscription/create'),
  activate: (data: { subscription_id: string; payer_email: string }) =>
    api.post('/subscription/activate', data),
  getStatus: () => api.get('/subscription/status'),
};
