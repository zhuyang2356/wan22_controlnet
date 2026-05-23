from app import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    avatar_url = db.Column(db.String(256))
    member_level = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)

    images = db.relationship('Image', backref='user', lazy='dynamic')
    tasks = db.relationship('Task', backref='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'avatarUrl': self.avatar_url,
            'memberLevel': self.member_level,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'lastLogin': self.last_login.isoformat() if self.last_login else None
        }


class Image(db.Model):
    __tablename__ = 'images'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    filename = db.Column(db.String(256), nullable=False)
    original_filename = db.Column(db.String(256))
    file_path = db.Column(db.String(512), nullable=False)
    file_size = db.Column(db.Integer)
    width = db.Column(db.Integer)
    height = db.Column(db.Integer)
    md5_hash = db.Column(db.String(32), index=True)
    thumbnail_path = db.Column(db.String(512))
    has_face = db.Column(db.Boolean, default=False)
    face_coords = db.Column(db.JSON)
    status = db.Column(db.String(20), default='ready')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'filename': self.filename,
            'originalFilename': self.original_filename,
            'filePath': self.file_path,
            'fileSize': self.file_size,
            'width': self.width,
            'height': self.height,
            'md5': self.md5_hash,
            'thumbnailUrl': f'/api/images/{self.id}/thumbnail',
            'previewUrl': f'/api/images/{self.id}/preview',
            'hasFace': self.has_face,
            'faceCoords': self.face_coords,
            'status': self.status,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'info': {
                'width': self.width,
                'height': self.height,
                'hasFace': self.has_face
            }
        }


class TemplateCategory(db.Model):
    __tablename__ = 'template_categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    description = db.Column(db.String(256))
    icon = db.Column(db.String(32))
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    templates = db.relationship('Template', backref='category', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'icon': self.icon
        }


class Template(db.Model):
    __tablename__ = 'templates'

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('template_categories.id'), index=True)
    name = db.Column(db.String(128), nullable=False)
    description = db.Column(db.String(512))
    video_path = db.Column(db.String(512), nullable=False)
    thumbnail_path = db.Column(db.String(512))
    skeleton_path = db.Column(db.String(512))
    duration = db.Column(db.Float, default=5.0)
    frame_count = db.Column(db.Integer)
    fps = db.Column(db.Integer, default=30)
    tags = db.Column(db.JSON)
    view_count = db.Column(db.Integer, default=0)
    use_count = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'categoryId': self.category_id,
            'category': self.category.to_dict() if self.category else None,
            'name': self.name,
            'description': self.description,
            'videoPath': self.video_path,
            'thumbnail': f'/api/templates/{self.id}/thumbnail',
            'skeleton': f'/api/templates/{self.id}/skeleton',
            'duration': self.duration,
            'fps': self.fps,
            'tags': self.tags or [],
            'viewCount': self.view_count,
            'useCount': self.use_count,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.String(64), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    image_id = db.Column(db.Integer, db.ForeignKey('images.id'), index=True)
    template_id = db.Column(db.Integer, db.ForeignKey('templates.id'), index=True)
    mode = db.Column(db.String(20), default='animation')  # animation or replace
    duration = db.Column(db.Integer, default=10)
    quality = db.Column(db.String(10), default='720p')
    motion_intensity = db.Column(db.Integer, default=50)
    status = db.Column(db.String(20), default='pending', index=True)  # pending, processing, success, failed, cancelled
    progress = db.Column(db.Integer, default=0)
    error_message = db.Column(db.Text)
    result_id = db.Column(db.Integer, db.ForeignKey('results.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)

    image = db.relationship('Image', foreign_keys=[image_id])
    template = db.relationship('Template', foreign_keys=[template_id])
    result = db.relationship('Result', foreign_keys=[result_id], post_update=True)

    def to_dict(self):
        return {
            'id': self.id,
            'taskId': self.task_id,
            'userId': self.user_id,
            'imageId': self.image_id,
            'templateId': self.template_id,
            'template': self.template.to_dict() if self.template else None,
            'mode': self.mode,
            'duration': self.duration,
            'quality': self.quality,
            'motionIntensity': self.motion_intensity,
            'status': self.status,
            'progress': self.progress,
            'errorMessage': self.error_message,
            'resultId': self.result_id,
            'resultUrl': self.result.to_dict()['videoUrl'] if self.result else None,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'startedAt': self.started_at.isoformat() if self.started_at else None,
            'completedAt': self.completed_at.isoformat() if self.completed_at else None
        }


class Result(db.Model):
    __tablename__ = 'results'

    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    video_path = db.Column(db.String(512), nullable=False)
    thumbnail_path = db.Column(db.String(512))
    video_size = db.Column(db.Integer)
    duration = db.Column(db.Float)
    width = db.Column(db.Integer)
    height = db.Column(db.Integer)
    quality = db.Column(db.String(10))
    status = db.Column(db.String(20), default='ready')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    task = db.relationship('Task', backref='result', single_parent=True)
    user = db.relationship('User', backref='results')

    def to_dict(self):
        return {
            'id': self.id,
            'taskId': self.task_id,
            'userId': self.user_id,
            'videoUrl': f'/api/results/{self.id}/video',
            'thumbnailUrl': f'/api/results/{self.id}/thumbnail' if self.thumbnail_path else None,
            'videoSize': self.video_size,
            'duration': self.duration,
            'width': self.width,
            'height': self.height,
            'quality': self.quality,
            'status': self.status,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }
