wan-animate-web/
├── frontend/                 # Vue.js 前端项目
│   ├── public/
│   ├── src/
│   │   ├── api/             # API 请求模块
│   │   ├── assets/          # 静态资源
│   │   ├── components/      # 公共组件
│   │   ├── router/          # 路由配置
│   │   ├── store/           # Vuex 状态管理
│   │   ├── utils/           # 工具函数
│   │   ├── views/           # 页面组件
│   │   ├── App.vue
│   │   └── main.js
│   ├── package.json
│   └── vite.config.js
├── backend/                  # Flask 后端项目
│   ├── app/
│   │   ├── routes/          # 路由模块
│   │   ├── models/          # 数据模型
│   │   ├── services/        # 业务逻辑
│   │   └── utils/           # 工具函数
│   ├── configs/
│   ├── requirements.txt
│   └── run.py
├── inference/                # 深度学习推理服务
│   ├── models/
│   ├── scripts/
│   └── wan_inference.py
├── deploy/                   # Docker 部署配置
│   ├── docker-compose.yml
│   ├── frontend/
│   ├── backend/
│   └── gpu/
└── README.md
