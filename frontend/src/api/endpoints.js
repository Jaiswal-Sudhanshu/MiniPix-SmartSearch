import apiClient from "./client";

export const authApi = {
  register: (payload) => apiClient.post("/auth/register", payload),
  login: (payload) => apiClient.post("/auth/login", payload),
};

export const chatApi = {
  sendMessage: (payload) => apiClient.post("/chat", payload),
  getHistory: (chatId) => apiClient.get(`/chat/${chatId}/history`),
};

export const moviesApi = {
  list: (params) => apiClient.get("/movies", { params }),
  get: (externalId) => apiClient.get(`/movies/${externalId}`),
};

export const searchApi = {
  search: (payload) => apiClient.post("/search", payload),
};

export const faqApi = {
  list: (params) => apiClient.get("/faq", { params }),
};
