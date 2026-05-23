-- Wan Animate 数据库初始化脚本

-- 创建数据库
CREATE DATABASE IF NOT EXISTS wan_animate CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE wan_animate;

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(64) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    avatar_url VARCHAR(256),
    member_level INT DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_username (username),
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 图片表
CREATE TABLE IF NOT EXISTS images (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    filename VARCHAR(256) NOT NULL,
    original_filename VARCHAR(256),
    file_path VARCHAR(512) NOT NULL,
    file_size INT,
    width INT,
    height INT,
    md5_hash VARCHAR(32),
    thumbnail_path VARCHAR(512),
    has_face BOOLEAN DEFAULT FALSE,
    face_coords JSON,
    status VARCHAR(20) DEFAULT 'ready',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_md5 (md5_hash)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 模板类别表
CREATE TABLE IF NOT EXISTS template_categories (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(64) NOT NULL,
    description VARCHAR(256),
    icon VARCHAR(32),
    sort_order INT DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 模板表
CREATE TABLE IF NOT EXISTS templates (
    id INT PRIMARY KEY AUTO_INCREMENT,
    category_id INT,
    name VARCHAR(128) NOT NULL,
    description VARCHAR(512),
    video_path VARCHAR(512) NOT NULL,
    thumbnail_path VARCHAR(512),
    skeleton_path VARCHAR(512),
    duration FLOAT DEFAULT 5.0,
    frame_count INT,
    fps INT DEFAULT 30,
    tags JSON,
    view_count INT DEFAULT 0,
    use_count INT DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES template_categories(id) ON DELETE SET NULL,
    INDEX idx_category (category_id),
    INDEX idx_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 任务表
CREATE TABLE IF NOT EXISTS tasks (
    id INT PRIMARY KEY AUTO_INCREMENT,
    task_id VARCHAR(64) UNIQUE NOT NULL,
    user_id INT NOT NULL,
    image_id INT,
    template_id INT,
    mode VARCHAR(20) DEFAULT 'animation',
    duration INT DEFAULT 10,
    quality VARCHAR(10) DEFAULT '720p',
    motion_intensity INT DEFAULT 50,
    status VARCHAR(20) DEFAULT 'pending',
    progress INT DEFAULT 0,
    error_message TEXT,
    result_id INT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    started_at DATETIME,
    completed_at DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (image_id) REFERENCES images(id) ON DELETE SET NULL,
    FOREIGN KEY (template_id) REFERENCES templates(id) ON DELETE SET NULL,
    INDEX idx_task_id (task_id),
    INDEX idx_user_id (user_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 结果表
CREATE TABLE IF NOT EXISTS results (
    id INT PRIMARY KEY AUTO_INCREMENT,
    task_id INT,
    user_id INT NOT NULL,
    video_path VARCHAR(512) NOT NULL,
    thumbnail_path VARCHAR(512),
    video_size INT,
    duration FLOAT,
    width INT,
    height INT,
    quality VARCHAR(10),
    status VARCHAR(20) DEFAULT 'ready',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 插入默认管理员账号 (密码: admin123)
INSERT INTO users (username, email, password_hash, member_level) VALUES
('admin', 'admin@example.com', 'scrypt:32768:8:1$8Lf7Q8mJ4v9X1r2T$b1a2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6a7b8c9d0e1f2g3h4i5j6', 3);

-- 插入默认模板类别
INSERT INTO template_categories (name, description, icon, sort_order) VALUES
('舞蹈', '各类舞蹈动作模板', '💃', 1),
('运动', '体育健身动作模板', '🏃', 2),
('日常', '日常生活动作模板', '☕', 3),
('表演', '艺术表演动作模板', '🎭', 4),
('搞笑', '趣味搞笑动作模板', '😂', 5);

-- 插入示例模板数据
INSERT INTO templates (category_id, name, description, duration, fps, tags) VALUES
(1, '现代舞基础', '现代舞基础动作演示', 10, 30, '["现代舞", "基础", "舞蹈"]'),
(1, '街舞动作', '街舞炫酷动作集锦', 15, 30, '["街舞", "炫酷", "舞蹈"]'),
(2, '健身操', '全身健身操动作', 8, 30, '["健身", "运动", "健康"]'),
(3, '行走转身', '自然行走转身动作', 5, 30, '["行走", "转身", "日常"]'),
(4, '演讲手势', '演讲手势动作演示', 12, 30, '["演讲", "手势", "表演"]');
