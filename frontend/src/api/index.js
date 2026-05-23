import axios from 'axios'
import { ElMessage } from 'element-plus'

const apiClient = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

apiClient.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.message || '请求失败'
    ElMessage.error(message)
    return Promise.reject(error)
  }
)

export const authAPI = {
  register: (data) => apiClient.post('/auth/register', data),
  login: (data) => apiClient.post('/auth/login', data),
  logout: () => apiClient.post('/auth/logout'),
  getProfile: () => apiClient.get('/auth/profile')
}

export const imageAPI = {
  upload: (formData, onProgress) => {
    return apiClient.post('/images/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (e) => {
        if (onProgress) onProgress(Math.round((e.loaded * 100) / e.total))
      }
    })
  },
  getList: (params) => apiClient.get('/images', { params }),
  getDetail: (id) => apiClient.get(`/images/${id}`),
  delete: (id) => apiClient.delete(`/images/${id}`)
}

export const templateAPI = {
  getList: (params) => apiClient.get('/templates', { params }),
  getDetail: (id) => apiClient.get(`/templates/${id}`),
  getCategories: () => apiClient.get('/templates/categories'),
  getSkeleton: (id) => apiClient.get(`/templates/${id}/skeleton`)
}

export const taskAPI = {
  create: (data) => apiClient.post('/tasks', data),
  getList: (params) => apiClient.get('/tasks', { params }),
  getDetail: (id) => apiClient.get(`/tasks/${id}`),
  cancel: (id) => apiClient.post(`/tasks/${id}/cancel`),
  retry: (id) => apiClient.post(`/tasks/${id}/retry`)
}

export const resultAPI = {
  getList: (params) => apiClient.get('/results', { params }),
  getDetail: (id) => apiClient.get(`/results/${id}`),
  getUrl: (id) => apiClient.get(`/results/${id}/url`)
}

export default apiClient
