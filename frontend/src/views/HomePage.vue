<template>
  <div class="home-page">
    <header class="header">
      <div class="container header-content">
        <div class="logo">
          <span class="logo-icon">🎬</span>
          <span class="logo-text">Wan2.2 Animate</span>
        </div>
        <nav class="nav">
          <router-link to="/">首页</router-link>
          <router-link to="/workspace">开始创作</router-link>
          <router-link to="/history">我的作品</router-link>
        </nav>
        <div class="auth-buttons">
          <template v-if="!userStore.isLoggedIn">
            <router-link to="/login" class="btn-login">登录</router-link>
            <router-link to="/register" class="btn-register">注册</router-link>
          </template>
          <template v-else>
            <el-dropdown @command="handleCommand">
              <span class="user-avatar">
                {{ userStore.userInfo.username?.charAt(0) || 'U' }}
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                  <el-dropdown-item command="history">我的作品</el-dropdown-item>
                  <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </div>
      </div>
    </header>

    <section class="hero">
      <div class="container">
        <h1 class="hero-title">让静态照片动起来</h1>
        <p class="hero-subtitle">
          基于Wan2.2 Animate模型，一键生成高质量人物动态视频
        </p>
        <div class="hero-actions">
          <router-link to="/workspace" class="btn-primary btn-large">
            立即体验
          </router-link>
          <a href="#features" class="btn-secondary">了解更多</a>
        </div>
      </div>
    </section>

    <section id="features" class="features">
      <div class="container">
        <h2 class="section-title">核心功能</h2>
        <div class="feature-grid">
          <div class="feature-card">
            <div class="feature-icon">📷</div>
            <h3>上传人物图片</h3>
            <p>支持JPG、PNG格式，自动人像分割和预处理</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">🎭</div>
            <h3>选择动作模板</h3>
            <p>丰富的视频模板库，支持骨骼动画预览</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">✨</div>
            <h3>智能动作迁移</h3>
            <p>基于Wan2.2 Animate，精准复制动作和表情</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">🎥</div>
            <h3>生成动态视频</h3>
            <p>支持720P高清输出，即时预览和下载</p>
          </div>
        </div>
      </div>
    </section>

    <section class="modes">
      <div class="container">
        <h2 class="section-title">两种创作模式</h2>
        <div class="mode-grid">
          <div class="mode-card">
            <div class="mode-badge">动画模式</div>
            <h3>角色动画</h3>
            <p>
              上传一张角色图片，结合参考视频的动作，
              让图片中的角色动起来，同时保留原图背景
            </p>
            <div class="mode-demo">
              <div class="demo-item">
                <span>源图片</span>
                <span class="arrow">→</span>
                <span>动态视频</span>
              </div>
            </div>
          </div>
          <div class="mode-card">
            <div class="mode-badge">替换模式</div>
            <h3>角色替换</h3>
            <p>
              将参考视频中的角色替换为您的目标角色，
              保留原视频的动作、表情和场景环境
            </p>
            <div class="mode-demo">
              <div class="demo-item">
                <span>替换角色</span>
                <span class="arrow">→</span>
                <span>场景一致</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <footer class="footer">
      <div class="container">
        <p>&copy; 2026 Wan2.2 Animate. 基于扩散模型的动态视频生成系统</p>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { useUserStore } from '@/store'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()
const router = useRouter()

const handleCommand = (command) => {
  switch (command) {
    case 'profile':
      break
    case 'history':
      router.push('/history')
      break
    case 'logout':
      userStore.logout()
      ElMessage.success('已退出登录')
      router.push('/')
      break
  }
}
</script>

<style lang="scss" scoped>
.home-page {
  min-height: 100vh;
}

.header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  z-index: 1000;

  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    height: 64px;
  }

  .logo {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 20px;
    font-weight: bold;
    color: #667eea;

    .logo-icon {
      font-size: 28px;
    }
  }

  .nav {
    display: flex;
    gap: 32px;

    a {
      color: #606266;
      text-decoration: none;
      font-weight: 500;
      transition: color 0.3s;

      &:hover {
        color: #667eea;
      }
    }
  }

  .auth-buttons {
    display: flex;
    align-items: center;
    gap: 16px;

    .btn-login,
    .btn-register {
      padding: 8px 20px;
      border-radius: 20px;
      text-decoration: none;
      font-weight: 500;
      transition: all 0.3s;
    }

    .btn-login {
      color: #667eea;
      &:hover {
        background: rgba(102, 126, 234, 0.1);
      }
    }

    .btn-register {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: white;
      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
      }
    }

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

.hero {
  padding: 160px 0 100px;
  text-align: center;
  color: white;

  .hero-title {
    font-size: 56px;
    font-weight: 700;
    margin-bottom: 20px;
    text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
  }

  .hero-subtitle {
    font-size: 24px;
    opacity: 0.9;
    margin-bottom: 40px;
  }

  .hero-actions {
    display: flex;
    gap: 20px;
    justify-content: center;

    .btn-primary {
      background: white;
      color: #667eea;
      padding: 16px 48px;
      font-size: 18px;
      border-radius: 30px;
      text-decoration: none;
      font-weight: 600;
      transition: all 0.3s;

      &:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
      }
    }

    .btn-secondary {
      background: transparent;
      color: white;
      padding: 16px 48px;
      font-size: 18px;
      border-radius: 30px;
      border: 2px solid white;
      text-decoration: none;
      font-weight: 600;
      transition: all 0.3s;

      &:hover {
        background: rgba(255, 255, 255, 0.1);
      }
    }
  }
}

.features,
.modes {
  padding: 80px 0;

  .section-title {
    font-size: 36px;
    text-align: center;
    margin-bottom: 50px;
    color: white;
  }
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;

  .feature-card {
    background: rgba(255, 255, 255, 0.95);
    padding: 32px 24px;
    border-radius: 16px;
    text-align: center;
    transition: transform 0.3s;

    &:hover {
      transform: translateY(-8px);
    }

    .feature-icon {
      font-size: 48px;
      margin-bottom: 16px;
    }

    h3 {
      font-size: 18px;
      margin-bottom: 12px;
      color: #303133;
    }

    p {
      color: #606266;
      font-size: 14px;
    }
  }
}

.modes {
  background: rgba(255, 255, 255, 0.05);

  .mode-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 40px;

    .mode-card {
      background: rgba(255, 255, 255, 0.95);
      padding: 40px;
      border-radius: 20px;
      position: relative;

      .mode-badge {
        position: absolute;
        top: -12px;
        left: 24px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 6px 16px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
      }

      h3 {
        font-size: 24px;
        margin-bottom: 16px;
        margin-top: 8px;
      }

      p {
        color: #606266;
        line-height: 1.8;
        margin-bottom: 24px;
      }

      .mode-demo {
        background: #f5f7fa;
        padding: 16px;
        border-radius: 12px;

        .demo-item {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 16px;

          .arrow {
            font-size: 24px;
            color: #667eea;
          }
        }
      }
    }
  }
}

.footer {
  text-align: center;
  padding: 30px 0;
  color: rgba(255, 255, 255, 0.7);
  font-size: 14px;
}

@media (max-width: 768px) {
  .feature-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .mode-grid {
    grid-template-columns: 1fr;
  }

  .hero-title {
    font-size: 36px !important;
  }

  .hero-subtitle {
    font-size: 18px !important;
  }
}
</style>
