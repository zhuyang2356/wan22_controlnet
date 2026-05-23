# Wan2.2 Animate - 动态视频生成系统

基于 Wan2.2 Animate 模型的动态视频生成系统企业级开发项目。用户上传人物图片，选择视频模板，即可生成具有真实动作效果的动态视频。

## 项目概述

本项目是一个完整的 B/S 架构 Web 应用，集成了阿里通义万相团队开源的 Wan2.2 Animate 模型，支持人物动作迁移和角色替换两大核心功能。

### 核心特性

- **动作迁移**: 将静态人物图片赋予动态动作
- **角色替换**: 在保持场景一致性的同时替换角色
- **智能重光照**: 自动匹配目标场景的光照条件
- **表情复制**: 精准复制参考视频中的面部表情
- **实时进度**: WebSocket 实时推送处理进度
- **高清输出**: 支持 480P 和 720P 视频输出

## 技术架构

```
┌─────────────────────────────────────────────────────────────┐
│                        客户端 (Browser)                      │
│                     Vue.js + Element Plus                     │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                       Nginx 反向代理                         │
│                   (静态资源 + API 路由)                        │
└─────────────────────────────────────────────────────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        ▼                       ▼                       ▼
┌───────────────┐       ┌───────────────┐       ┌───────────────┐
│  Flask API    │       │  GPU 推理服务  │       │    MySQL      │
│  (后端服务)    │       │ (Wan2.2模型)  │       │   (数据库)    │
└───────────────┘       └───────────────┘       └───────────────┘
        │
        ▼
┌───────────────┐       ┌───────────────┐
│    Redis      │       │    Celery     │
│ (缓存/消息队列) │       │  (任务队列)    │
└───────────────┘       └───────────────┘
```

## 项目结构

```
wan-animate-web/
├── frontend/                 # Vue.js 前端项目
│   ├── src/
│   │   ├── api/             # API 请求模块
│   │   ├── assets/          # 静态资源
│   │   ├── components/      # 公共组件
│   │   ├── router/          # 路由配置
│   │   ├── store/           # Vuex 状态管理
│   │   ├── utils/           # 工具函数
│   │   ├── views/           # 页面组件
│   │   └── App.vue
│   └── package.json
├── backend/                  # Flask 后端项目
│   ├── app/
│   │   ├── routes/          # API 路由
│   │   ├── models/          # 数据模型
│   │   ├── services/        # 业务逻辑
│   │   └── utils/           # 工具函数
│   ├── configs/
│   └── requirements.txt
├── inference/                # GPU 推理服务
│   ├── wan_inference.py     # Wan2.2 推理管道
│   └── api.py               # FastAPI 服务
├── deploy/                   # Docker 部署配置
│   ├── docker-compose.yml
│   ├── frontend/
│   ├── backend/
│   ├── gpu/
│   └── init.sql
└── README.md
```

## 快速开始

### 环境要求

- Docker & Docker Compose
- NVIDIA GPU (推荐 RTX 3090 / A100, 24GB+ 显存)
- CUDA 12.1+
- 50GB+ 存储空间

### 1. 克隆项目

```bash
git clone https://github.com/your-repo/wan-animate-web.git
cd wan-animate-web
```

### 2. 配置环境变量

```bash
# 创建环境变量文件
cat > .env << EOF
# 数据库配置
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=wan_animate

# 安全配置
SECRET_KEY=your-secret-key-change-in-production
JWT_SECRET_KEY=your-jwt-secret-key

# 可选配置
CUDA_VISIBLE_DEVICES=0
EOF
```

### 3. 启动服务

```bash
# 仅启动基础服务（不含 GPU 推理）
docker-compose up -d frontend backend db redis

# 启动全部服务（包括 GPU 推理）
docker-compose up -d
```

### 4. 访问应用

- 前端地址: http://localhost:3000
- 后端 API: http://localhost:5000
- 推理服务: http://localhost:8000

## 开发指南

### 前端开发

```bash
cd frontend
npm install
npm run dev
```

### 后端开发

```bash
cd backend
pip install -r requirements.txt
python run.py
```

### GPU 推理服务

```bash
cd inference
pip install -r requirements.txt
python api.py
```

## API 文档

### 认证接口

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/auth/register | 用户注册 |
| POST | /api/auth/login | 用户登录 |
| POST | /api/auth/logout | 退出登录 |
| GET | /api/auth/profile | 获取用户信息 |

### 图片接口

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/images/upload | 上传图片 |
| GET | /api/images | 获取图片列表 |
| GET | /api/images/:id | 获取图片详情 |
| DELETE | /api/images/:id | 删除图片 |

### 模板接口

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/templates | 获取模板列表 |
| GET | /api/templates/categories | 获取模板分类 |
| GET | /api/templates/:id | 获取模板详情 |
| GET | /api/templates/:id/skeleton | 获取骨骼数据 |

### 任务接口

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/tasks | 创建任务 |
| GET | /api/tasks | 获取任务列表 |
| GET | /api/tasks/:id | 获取任务详情 |
| POST | /api/tasks/:id/cancel | 取消任务 |
| POST | /api/tasks/:id/retry | 重试任务 |

## 模型下载

Wan2.2 Animate 模型需要从 HuggingFace 或 ModelScope 下载：

```bash
# 创建模型目录
mkdir -p models/wan2.2

# 下载模型 (示例)
# 请参考 Wan2.2 官方文档获取模型下载链接
```

## 技术栈

### 前端

- Vue.js 3.4+
- Vue Router 4
- Pinia 2.1+
- Element Plus 2.5+
- Axios
- Socket.IO Client

### 后端

- Python 3.10+
- Flask 3.0+
- SQLAlchemy 2.0+
- Flask-JWT-Extended
- Flask-SocketIO
- Celery 5.3+

### 深度学习

- PyTorch 2.0+
- Diffusers 0.25+
- Transformers 4.36+
- ControlNet
- Wan2.2 Animate

### 基础设施

- Docker & Docker Compose
- MySQL 8.0
- Redis 7
- Nginx
- NVIDIA CUDA/cuDNN

## 配置说明

### 环境变量

| 变量名 | 描述 | 默认值 |
|--------|------|--------|
| DATABASE_URL | 数据库连接地址 | mysql+pymysql://... |
| REDIS_URL | Redis 连接地址 | redis://localhost:6379/0 |
| SECRET_KEY | Flask 密钥 | - |
| JWT_SECRET_KEY | JWT 密钥 | - |
| INFERENCE_SERVICE_URL | 推理服务地址 | http://localhost:8000 |
| OUTPUT_DIR | 输出目录 | /data/outputs |
| CUDA_VISIBLE_DEVICES | GPU 设备号 | 0 |

### 视频模板

将视频模板放置在 `/data/templates` 目录下，并预先提取骨骼数据。模板信息需要录入数据库。

## 部署说明

### Docker 部署 (推荐)

```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

### 生产环境

1. 配置 HTTPS
2. 启用防火墙
3. 配置备份策略
4. 启用监控告警

## 性能优化

- 使用 Redis 缓存热点数据
- GPU 并行处理多个任务
- 异步任务队列
- 图片 CDN 加速
- 视频流媒体服务

## 常见问题

### Q: GPU 显存不足怎么办？
A: 降低视频质量至 480P，或减少批次大小。

### Q: 视频生成时间过长？
A: 检查 GPU 利用率，确保模型已正确加载到 GPU。

### Q: 如何添加新的视频模板？
A: 将视频放入模板目录，使用骨骼提取脚本处理，然后录入数据库。

## 许可证

MIT License

## 致谢

- [Wan2.2 Animate](https://wanimate.net/) - 阿里通义万相团队
- [Vue.js](https://vuejs.org/)
- [Flask](https://flask.palletsprojects.com/)
- [PyTorch](https://pytorch.org/)
