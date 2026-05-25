import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Video APIs
export const videoAPI = {
  generateVideo: (data) => api.post('/videos/generate', data),
  listVideos: (skip = 0, limit = 20, status = null) => {
    let url = `/videos?skip=${skip}&limit=${limit}`
    if (status) url += `&status=${status}`
    return api.get(url)
  },
  getVideo: (id) => api.get(`/videos/${id}`),
  approveVideo: (id) => api.post(`/videos/${id}/approve`, {}),
  rejectVideo: (id, reason = '') => api.post(`/videos/${id}/reject`, { reason }),
  regenerateVideo: (id, options = {}) => api.post(`/videos/${id}/regenerate`, options),
  uploadToYoutube: (id, data) => api.post(`/youtube/upload/${id}`, data)
}

// Telegram API
export const telegramAPI = {
  webhook: (data) => api.post('/telegram/webhook', data)
}

export default api
