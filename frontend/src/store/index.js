import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || '{}'))

  const isLoggedIn = computed(() => !!token.value)

  function setToken(newToken) {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  function setUserInfo(info) {
    userInfo.value = info
    localStorage.setItem('userInfo', JSON.stringify(info))
  }

  function logout() {
    token.value = ''
    userInfo.value = {}
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    setToken,
    setUserInfo,
    logout
  }
})

export const useTaskStore = defineStore('task', () => {
  const currentTask = ref(null)
  const taskList = ref([])
  const processingProgress = ref(0)

  function setCurrentTask(task) {
    currentTask.value = task
  }

  function updateProgress(progress) {
    processingProgress.value = progress
  }

  function clearTask() {
    currentTask.value = null
    processingProgress.value = 0
  }

  return {
    currentTask,
    taskList,
    processingProgress,
    setCurrentTask,
    updateProgress,
    clearTask
  }
})
