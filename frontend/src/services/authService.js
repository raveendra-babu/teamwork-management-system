import { api, tokenStorage, unwrapList } from './api';

export const authService = {
  async login(email, password) {
    const { data } = await api.post('/accounts/auth/login/', { email, password });
    tokenStorage.setSession({ access: data.access, refresh: data.refresh, user: data.user });
    return data;
  },
  async register(payload) {
    const { data } = await api.post('/accounts/auth/register/', payload);
    tokenStorage.setSession({ access: data.access, refresh: data.refresh, user: data.user });
    return data;
  },
  async logout() {
    const refresh = tokenStorage.getRefresh();
    try {
      if (refresh) await api.post('/accounts/auth/logout/', { refresh });
    } finally {
      tokenStorage.clear();
    }
  },
  async me() {
    const { data } = await api.get('/accounts/auth/me/');
    return data;
  },
  async getOrganizations() {
    const { data } = await api.get('/accounts/organizations/');
    return unwrapList(data);
  },
  async getUsers() {
    const { data } = await api.get('/accounts/users/');
    return unwrapList(data);
  },
};
