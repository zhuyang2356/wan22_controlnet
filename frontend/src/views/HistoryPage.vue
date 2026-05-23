<template>
  <div class="history-page">
    <header class="header">
      <div class="header-left">
        <router-link to="/" class="logo">
          <span class="logo-icon">🎬</span>
          <span>Wan2.2 Animate</span>
        </router-link>
      </div>
      <div class="header-right">
        <el-button @click="router.push('/workspace')">开始创作</el-button>
        <el-dropdown @command="handleCommand">
          <span class="user-avatar">
            {{ userStore.userInfo.username?.charAt(0) || 'U' }}
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </header>

    <main class="history-main">
      <div class="history-container">
        <h1 class="page-title">我的作品</h1>

        <div class="filter-bar">
          <el-select
            v-model="filterStatus"
            placeholder="筛选状态"
            clearable
            @change="loadHistory"
          >
            <el-option label="全部" value="" />
            <el-option label="处理中" value="processing" />
            <el-option label="已完成" value="success" />
            <el-option label="失败" value="failed" />
          </el-select>
        </div>

        <div v-loading="loading" class="history-grid">
          <template v-if="historyList.length > 0">
            <div
              v-for="item in historyList"
              :key="item.id"
              class="history-card"
            >
              <div class="card-thumbnail">
                <video
                  v-if="item.status === 'success' && item.resultUrl"
                  :src="item.resultUrl"
                  class="thumbnail-video"
                  @mouseenter="handleVideoHover(item, true)"
                  @mouseleave="handleVideoHover(item, false)"
                />
                <img
                  v-else
                  :src="item.template?.thumbnail || '/placeholder.png'"
                  class="thumbnail-image"
                />
                <div class="card-status">
                  <el-tag
                    :type="getStatusType(item.status)"
                    size="small"
                  >
                    {{ getStatusText(item.status) }}
                  </el-tag>
                </div>
              </div>

              <div class="card-info">
                <h4>{{ item.template?.name || '未命名作品' }}</h4>
                <p class="card-time">{{ formatTime(item.createdAt) }}</p>
                <p class="card-mode">
                  {{ item.mode === 'animation' ? '动画模式' : '替换模式' }}
                </p>
              </div>

              <div class="card-actions">
                <template v-if="item.status === 'success'">
                  <el-button type="primary" size="small" @click="previewVideo(item)">
                    预览
                  </el-button>
                  <el-button size="small" @click="downloadVideo(item)">
                    下载
                  </el-button>
                  <el-button type="danger" size="small" @click="deleteItem(item)">
                    删除
                  </el-button>
                </template>
                <template v-else-if="item.status === 'failed'">
                  <el-button type="warning" size="small" @click="retryTask(item)">
                    重试
                  </el-button>
                  <el-button type="danger" size="small" @click="deleteItem(item)">
                    删除
                  </el-button>
                </template>
                <template v-else>
                  <el-progress
                    :percentage="item.progress || 0"
                    :stroke-width="6"
                    style="width: 100%"
                  />
                </template>
              </div>
            </div>
          </template>
          <el-empty v-else description="暂无作品记录" />
        </div>

        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="totalCount"
          layout="prev, pager, next"
          @current-change="loadHistory"
        />
      </div>
    </main>

    <!-- 视频预览对话框 -->
    <el-dialog
      v-model="previewDialogVisible"
      title="视频预览"
      width="800px"
      destroy-on-close
    >
      <video
        v-if="previewVideoUrl"
        :src="previewVideoUrl"
        controls
        autoplay
        style="width: 100%; border-radius: 8px"
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store'
import { taskAPI, resultAPI } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const historyList = ref([])
const filterStatus = ref('')
const currentPage = ref(1)
const pageSize = ref(12)
const totalCount = ref(0)

const previewDialogVisible = ref(false)
const previewVideoUrl = ref('')

const loadHistory = async () => {
  loading.value = true
  try {
    const res = await taskAPI.getList({
      status: filterStatus.value,
      page: currentPage.value,
      pageSize: pageSize.value
    })
    historyList.value = res.data
    totalCount.value = res.total
  } catch (error) {
    console.error('加载历史记录失败:', error)
  } finally {
    loading.value = false
  }
}

const getStatusType = (status) => {
  const types = {
    pending: 'info',
    processing: 'warning',
    success: 'success',
    failed: 'danger'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    pending: '等待中',
    processing: '处理中',
    success: '已完成',
    failed: '失败'
  }
  return texts[status] || status
}

const formatTime = (time) => {
  if (!time) return ''
  return new Date(time).toLocaleString('zh-CN')
}

const handleVideoHover = (item, isHover) => {
  const video = event.target
  if (isHover) {
    video.play()
  } else {
    video.pause()
    video.currentTime = 0
  }
}

const previewVideo = (item) => {
  previewVideoUrl.value = item.resultUrl
  previewDialogVisible.value = true
}

const downloadVideo = (item) => {
  if (item.resultUrl) {
    const link = document.createElement('a')
    link.href = item.resultUrl
    link.download = `wan_animate_${item.id}.mp4`
    link.click()
  }
}

const retryTask = async (item) => {
  try {
    await taskAPI.retry(item.id)
    ElMessage.success('任务已重新提交')
    loadHistory()
  } catch (error) {
    ElMessage.error('重试失败')
  }
}

const deleteItem = async (item) => {
  try {
    await ElMessageBox.confirm('确定要删除这个作品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await resultAPI.delete(item.id)
    ElMessage.success('删除成功')
    loadHistory()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handleCommand = (command) => {
  if (command === 'logout') {
    userStore.logout()
    router.push('/')
  }
}

onMounted(() => {
  loadHistory()
})
</script>

<style lang="scss" scoped>
.history-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 32px;
  height: 64px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);

  .header-left {
    .logo {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 20px;
      font-weight: bold;
      color: #667eea;
      text-decoration: none;
    }
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 16px;

    .user-avatar {
      width: 36px;
      height: 36px;
      border-radius: 50%;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: white;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: bold;
      cursor: pointer;
    }
  }
}

.history-main {
  padding: 32px;
}

.history-container {
  max-width: 1200px;
  margin: 0 auto;

  .page-title {
    text-align: center;
    color: white;
    font-size: 32px;
    margin-bottom: 32px;
  }
}

.filter-bar {
  margin-bottom: 24px;

  .el-select {
    width: 140px;
  }
}

.history-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
  min-height: 400px;
}

.history-card {
  background: white;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s;

  &:hover {
    transform: translateY(-8px);
  }

  .card-thumbnail {
    position: relative;
    height: 180px;
    background: #f5f7fa;

    .thumbnail-video,
    .thumbnail-image {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }

    .card-status {
      position: absolute;
      top: 8px;
      left: 8px;
    }
  }

  .card-info {
    padding: 16px;

    h4 {
      font-size: 14px;
      color: #303133;
      margin-bottom: 8px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .card-time {
      font-size: 12px;
      color: #909399;
      margin-bottom: 4px;
    }

    .card-mode {
      font-size: 12px;
      color: #667eea;
    }
  }

  .card-actions {
    padding: 12px 16px;
    border-top: 1px solid #f0f0f0;
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }
}

.el-pagination {
  justify-content: center;
  margin-top: 32px;
}

@media (max-width: 1200px) {
  .history-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .history-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .history-grid {
    grid-template-columns: 1fr;
  }
}
</style>
