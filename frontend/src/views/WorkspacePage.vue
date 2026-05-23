<template>
  <div class="workspace-page">
    <header class="header">
      <div class="header-left">
        <router-link to="/" class="logo">
          <span class="logo-icon">🎬</span>
          <span>Wan2.2 Animate</span>
        </router-link>
      </div>
      <div class="header-right">
        <el-button @click="router.push('/history')">我的作品</el-button>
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

    <main class="workspace-main">
      <div class="workspace-container">
        <h1 class="page-title">创作动态视频</h1>

        <div class="workspace-grid">
          <!-- 左侧：图片上传 -->
          <div class="upload-section glass-card">
            <h3>1. 上传人物图片</h3>
            <div
              class="upload-area"
              :class="{ 'has-image': previewImage }"
              @click="triggerUpload"
              @dragover.prevent="onDragOver"
              @dragleave="onDragLeave"
              @drop.prevent="onDrop"
            >
              <template v-if="!previewImage">
                <div class="upload-placeholder">
                  <el-icon :size="48"><Upload /></el-icon>
                  <p>点击或拖拽上传图片</p>
                  <span>支持 JPG、PNG 格式，最大 30MB</span>
                </div>
              </template>
              <template v-else>
                <img :src="previewImage" alt="预览" class="preview-image" />
                <div class="preview-overlay">
                  <el-button type="danger" size="small" @click.stop="removeImage">
                    删除
                  </el-button>
                </div>
              </template>
            </div>

            <input
              ref="fileInput"
              type="file"
              accept="image/jpeg,image/png"
              style="display: none"
              @change="handleFileChange"
            />

            <div v-if="uploadProgress > 0 && uploadProgress < 100" class="upload-progress">
              <el-progress :percentage="uploadProgress" :stroke-width="8" />
              <span>上传中...</span>
            </div>

            <!-- 人像检测结果 -->
            <div v-if="imageInfo" class="image-info">
              <h4>图片信息</h4>
              <p>尺寸: {{ imageInfo.width }} × {{ imageInfo.height }}</p>
              <p>状态: {{ imageInfo.hasFace ? '已检测到人脸' : '未检测到人脸' }}</p>
            </div>
          </div>

          <!-- 中间：模板选择 -->
          <div class="template-section glass-card">
            <h3>2. 选择动作模板</h3>

            <div class="template-filters">
              <el-select
                v-model="selectedCategory"
                placeholder="选择类别"
                clearable
                @change="loadTemplates"
              >
                <el-option
                  v-for="cat in categories"
                  :key="cat.id"
                  :label="cat.name"
                  :value="cat.id"
                />
              </el-select>
              <el-input
                v-model="searchKeyword"
                placeholder="搜索模板"
                clearable
                @input="debouncedSearch"
              >
                <template #prefix>
                  <el-icon><Search /></el-icon>
                </template>
              </el-input>
            </div>

            <div class="template-grid">
              <div
                v-for="template in templates"
                :key="template.id"
                class="template-card"
                :class="{ active: selectedTemplate?.id === template.id }"
                @click="selectTemplate(template)"
              >
                <div class="template-thumbnail">
                  <img :src="template.thumbnail" :alt="template.name" />
                  <div class="template-duration">{{ template.duration }}s</div>
                  <div v-if="selectedTemplate?.id === template.id" class="template-selected">
                    <el-icon><Check /></el-icon>
                  </div>
                </div>
                <div class="template-info">
                  <span class="template-name">{{ template.name }}</span>
                  <span class="template-category">{{ template.category }}</span>
                </div>
              </div>
            </div>

            <el-pagination
              v-model:current-page="currentPage"
              :page-size="pageSize"
              :total="totalTemplates"
              layout="prev, pager, next"
              @current-change="loadTemplates"
            />
          </div>

          <!-- 右侧：设置与生成 -->
          <div class="settings-section glass-card">
            <h3>3. 生成设置</h3>

            <div class="setting-group">
              <label>创作模式</label>
              <el-radio-group v-model="generateMode" size="large">
                <el-radio-button value="animation">动画模式</el-radio-button>
                <el-radio-button value="replace">替换模式</el-radio-button>
              </el-radio-group>
            </div>

            <div class="setting-group">
              <label>视频时长</label>
              <el-select v-model="videoDuration">
                <el-option label="5秒" :value="5" />
                <el-option label="10秒" :value="10" />
                <el-option label="15秒" :value="15" />
              </el-select>
            </div>

            <div class="setting-group">
              <label>输出质量</label>
              <el-select v-model="videoQuality">
                <el-option label="480P（快速）" value="480p" />
                <el-option label="720P（高清）" value="720p" />
              </el-select>
            </div>

            <div class="setting-group">
              <label>运动强度</label>
              <el-slider v-model="motionIntensity" :min="0" :max="100" show-input />
            </div>

            <div class="generate-actions">
              <el-button
                type="primary"
                size="large"
                :disabled="!canGenerate"
                :loading="generating"
                class="generate-btn"
                @click="startGenerate"
              >
                {{ generating ? '生成中...' : '开始生成' }}
              </el-button>
            </div>

            <!-- 生成进度 -->
            <div v-if="generating || taskProgress > 0" class="generate-progress">
              <h4>生成进度</h4>
              <el-progress
                :percentage="taskProgress"
                :stroke-width="10"
                :status="taskProgress === 100 ? 'success' : ''"
              />
              <p class="progress-text">{{ progressText }}</p>
            </div>

            <!-- 生成结果 -->
            <div v-if="generatedVideo" class="generated-result">
              <h4>生成完成</h4>
              <video :src="generatedVideo" controls class="result-video" />
              <div class="result-actions">
                <el-button type="primary" @click="downloadVideo">下载视频</el-button>
                <el-button @click="createNewTask">创建新任务</el-button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>

    <!-- 通知提示 -->
    <el-notification
      v-if="notification.show"
      :title="notification.title"
      :type="notification.type"
      :message="notification.message"
      :duration="3000"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store'
import { imageAPI, templateAPI, taskAPI, resultAPI } from '@/api'
import { calculateMD5, debounce } from '@/utils'
import { ElMessage } from 'element-plus'
import { Upload, Search, Check } from '@element-plus/icons-vue'
import { io } from 'socket.io-client'

const router = useRouter()
const userStore = useUserStore()

// 上传相关
const fileInput = ref(null)
const previewImage = ref('')
const uploadedImageId = ref('')
const uploadProgress = ref(0)
const imageInfo = ref(null)

// 模板相关
const templates = ref([])
const selectedTemplate = ref(null)
const categories = ref([])
const selectedCategory = ref('')
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(12)
const totalTemplates = ref(0)

// 生成相关
const generateMode = ref('animation')
const videoDuration = ref(10)
const videoQuality = ref('720p')
const motionIntensity = ref(50)
const generating = ref(false)
const taskProgress = ref(0)
const progressText = ref('')
const generatedVideo = ref('')
const currentTaskId = ref('')

// 通知
const notification = ref({ show: false, title: '', type: '', message: '' })

// Socket.IO
let socket = null

const canGenerate = computed(() => {
  return uploadedImageId.value && selectedTemplate.value
})

const debouncedSearch = debounce(() => {
  loadTemplates()
}, 500)

const triggerUpload = () => {
  fileInput.value?.click()
}

const handleFileChange = async (e) => {
  const file = e.target.files?.[0]
  if (file) {
    await uploadImage(file)
  }
}

const onDragOver = () => {}

const onDragLeave = () => {}

const onDrop = async (e) => {
  const file = e.dataTransfer?.files?.[0]
  if (file && file.type.startsWith('image/')) {
    await uploadImage(file)
  }
}

const uploadImage = async (file) => {
  try {
    const md5 = await calculateMD5(file)
    const formData = new FormData()
    formData.append('file', file)
    formData.append('md5', md5)

    uploadProgress.value = 0
    const res = await imageAPI.upload(formData, (progress) => {
      uploadProgress.value = progress
    })

    uploadedImageId.value = res.imageId
    previewImage.value = res.previewUrl
    imageInfo.value = res.info
    ElMessage.success('图片上传成功')
  } catch (error) {
    ElMessage.error('图片上传失败')
    console.error(error)
  }
}

const removeImage = () => {
  previewImage.value = ''
  uploadedImageId.value = ''
  imageInfo.value = null
}

const loadCategories = async () => {
  try {
    const res = await templateAPI.getCategories()
    categories.value = res.data
  } catch (error) {
    console.error('加载类别失败:', error)
  }
}

const loadTemplates = async () => {
  try {
    const res = await templateAPI.getList({
      category: selectedCategory.value,
      keyword: searchKeyword.value,
      page: currentPage.value,
      pageSize: pageSize.value
    })
    templates.value = res.data
    totalTemplates.value = res.total
  } catch (error) {
    console.error('加载模板失败:', error)
  }
}

const selectTemplate = (template) => {
  selectedTemplate.value = template
}

const startGenerate = async () => {
  if (!canGenerate.value) {
    ElMessage.warning('请先上传图片并选择模板')
    return
  }

  try {
    generating.value = true
    taskProgress.value = 0
    progressText.value = '正在创建任务...'

    const res = await taskAPI.create({
      imageId: uploadedImageId.value,
      templateId: selectedTemplate.value.id,
      mode: generateMode.value,
      duration: videoDuration.value,
      quality: videoQuality.value,
      motionIntensity: motionIntensity.value
    })

    currentTaskId.value = res.taskId
    progressText.value = '任务已创建，等待处理...'

    // 连接WebSocket
    connectSocket(res.taskId)
  } catch (error) {
    ElMessage.error('创建任务失败')
    generating.value = false
  }
}

const connectSocket = (taskId) => {
  socket = io('/ws', {
    transports: ['websocket']
  })

  socket.on('connect', () => {
    socket.emit('join', { taskId })
  })

  socket.on('progress', (data) => {
    taskProgress.value = data.progress
    progressText.value = data.message
  })

  socket.on('complete', (data) => {
    taskProgress.value = 100
    progressText.value = '生成完成！'
    generatedVideo.value = data.videoUrl
    generating.value = false
    showNotification('生成完成', 'success', '视频已生成成功，可以预览和下载')
    socket?.disconnect()
  })

  socket.on('error', (data) => {
    ElMessage.error(data.message || '生成失败')
    generating.value = false
    socket?.disconnect()
  })
}

const downloadVideo = () => {
  if (generatedVideo.value) {
    const link = document.createElement('a')
    link.href = generatedVideo.value
    link.download = `wan_animate_${Date.now()}.mp4`
    link.click()
  }
}

const createNewTask = () => {
  currentTaskId.value = ''
  generatedVideo.value = ''
  taskProgress.value = 0
  progressText.value = ''
}

const showNotification = (title, type, message) => {
  notification.value = { show: true, title, type, message }
  setTimeout(() => {
    notification.value.show = false
  }, 3000)
}

const handleCommand = (command) => {
  if (command === 'logout') {
    userStore.logout()
    router.push('/')
  }
}

onMounted(() => {
  loadCategories()
  loadTemplates()
})

onUnmounted(() => {
  socket?.disconnect()
})
</script>

<style lang="scss" scoped>
.workspace-page {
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

.workspace-main {
  padding: 32px;
}

.workspace-container {
  max-width: 1600px;
  margin: 0 auto;

  .page-title {
    text-align: center;
    color: white;
    font-size: 32px;
    margin-bottom: 32px;
  }
}

.workspace-grid {
  display: grid;
  grid-template-columns: 1fr 2fr 1fr;
  gap: 24px;
}

.glass-card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);

  h3 {
    font-size: 18px;
    color: #303133;
    margin-bottom: 20px;
    padding-bottom: 12px;
    border-bottom: 2px solid #f0f0f0;
  }
}

.upload-section {
  .upload-area {
    border: 2px dashed #dcdfe6;
    border-radius: 12px;
    padding: 40px 20px;
    text-align: center;
    cursor: pointer;
    transition: all 0.3s;
    position: relative;
    min-height: 300px;
    display: flex;
    align-items: center;
    justify-content: center;

    &:hover {
      border-color: #667eea;
      background: rgba(102, 126, 234, 0.05);
    }

    &.has-image {
      padding: 0;
      border-style: solid;
    }

    .upload-placeholder {
      color: #909399;

      p {
        margin: 16px 0 8px;
        font-size: 16px;
        color: #606266;
      }

      span {
        font-size: 12px;
      }
    }

    .preview-image {
      width: 100%;
      height: 300px;
      object-fit: cover;
      border-radius: 12px;
    }

    .preview-overlay {
      position: absolute;
      inset: 0;
      background: rgba(0, 0, 0, 0.5);
      display: flex;
      align-items: center;
      justify-content: center;
      opacity: 0;
      transition: opacity 0.3s;
      border-radius: 12px;
    }

    &:hover .preview-overlay {
      opacity: 1;
    }
  }

  .upload-progress {
    margin-top: 16px;

    span {
      display: block;
      text-align: center;
      margin-top: 8px;
      color: #606266;
      font-size: 14px;
    }
  }

  .image-info {
    margin-top: 16px;
    padding: 12px;
    background: #f5f7fa;
    border-radius: 8px;

    h4 {
      font-size: 14px;
      margin-bottom: 8px;
    }

    p {
      font-size: 12px;
      color: #606266;
      margin: 4px 0;
    }
  }
}

.template-section {
  .template-filters {
    display: flex;
    gap: 12px;
    margin-bottom: 20px;

    .el-select {
      width: 140px;
    }

    .el-input {
      flex: 1;
    }
  }

  .template-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    max-height: 400px;
    overflow-y: auto;
    padding: 4px;

    &::-webkit-scrollbar {
      width: 6px;
    }

    &::-webkit-scrollbar-thumb {
      background: #dcdfe6;
      border-radius: 3px;
    }
  }

  .template-card {
    border: 2px solid transparent;
    border-radius: 12px;
    overflow: hidden;
    cursor: pointer;
    transition: all 0.3s;

    &:hover {
      transform: translateY(-4px);
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    }

    &.active {
      border-color: #667eea;
    }

    .template-thumbnail {
      position: relative;
      height: 120px;

      img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }

      .template-duration {
        position: absolute;
        bottom: 4px;
        right: 4px;
        background: rgba(0, 0, 0, 0.6);
        color: white;
        padding: 2px 6px;
        border-radius: 4px;
        font-size: 11px;
      }

      .template-selected {
        position: absolute;
        top: 4px;
        right: 4px;
        width: 24px;
        height: 24px;
        background: #667eea;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
      }
    }

    .template-info {
      padding: 8px;
      background: #f5f7fa;

      .template-name {
        display: block;
        font-size: 13px;
        font-weight: 500;
        color: #303133;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }

      .template-category {
        font-size: 11px;
        color: #909399;
      }
    }
  }

  .el-pagination {
    margin-top: 16px;
    justify-content: center;
  }
}

.settings-section {
  .setting-group {
    margin-bottom: 24px;

    label {
      display: block;
      font-size: 14px;
      color: #606266;
      margin-bottom: 8px;
    }
  }

  .generate-actions {
    margin-top: 32px;

    .generate-btn {
      width: 100%;
      height: 48px;
      font-size: 16px;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      border: none;
    }
  }

  .generate-progress {
    margin-top: 24px;
    padding: 16px;
    background: #f5f7fa;
    border-radius: 12px;

    h4 {
      font-size: 14px;
      margin-bottom: 12px;
    }

    .progress-text {
      text-align: center;
      margin-top: 8px;
      font-size: 13px;
      color: #606266;
    }
  }

  .generated-result {
    margin-top: 24px;
    padding: 16px;
    background: #ecf5ff;
    border-radius: 12px;

    h4 {
      font-size: 14px;
      margin-bottom: 12px;
      color: #409eff;
    }

    .result-video {
      width: 100%;
      border-radius: 8px;
      margin-bottom: 12px;
    }

    .result-actions {
      display: flex;
      gap: 12px;

      .el-button {
        flex: 1;
      }
    }
  }
}

@media (max-width: 1200px) {
  .workspace-grid {
    grid-template-columns: 1fr 1fr;
  }

  .settings-section {
    grid-column: span 2;
  }
}

@media (max-width: 768px) {
  .workspace-grid {
    grid-template-columns: 1fr;
  }

  .settings-section {
    grid-column: span 1;
  }

  .template-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
