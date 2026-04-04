import { create } from 'zustand';
import AsyncStorage from '@react-native-async-storage/async-storage';

interface User {
  email: string;
  name: string;
  is_premium: boolean;
  predictions_today?: number;
}

interface AuthState {
  token: string | null;
  user: User | null;
  isLoading: boolean;
  setToken: (token: string) => Promise<void>;
  setUser: (user: User) => void;
  logout: () => Promise<void>;
  loadAuth: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  token: null,
  user: null,
  isLoading: true,
  
  setToken: async (token: string) => {
    await AsyncStorage.setItem('auth_token', token);
    set({ token });
  },
  
  setUser: (user: User) => {
    set({ user });
  },
  
  logout: async () => {
    await AsyncStorage.removeItem('auth_token');
    set({ token: null, user: null });
  },
  
  loadAuth: async () => {
    const token = await AsyncStorage.getItem('auth_token');
    set({ token, isLoading: false });
  },
}));
