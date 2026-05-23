from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Task, Image, Template, Result
from app.services.inference_service import submit_inference_task
import uuid
from datetime import datetime

bp = Blueprint('tasks', __name__, url_prefix='/api/tasks')

@bp.route('', methods=['POST'])
@jwt_required()
def create_task():
    user_id = get_jwt_identity()
    data = request.get_json()

    if not data:
        return jsonify({'message': '请求数据不能为空'}), 400

    image_id = data.get('imageId')
    template_id = data.get('templateId')
    mode = data.get('mode', 'animation')
    duration = data.get('duration', 10)
    quality = data.get('quality', '720p')
    motion_intensity = data.get('motionIntensity', 50)

    if not image_id or not template_id:
        return jsonify({'message': '图片和模板不能为空'}), 400

    image = Image.query.filter_by(id=image_id, user_id=user_id).first()
    if not image:
        return jsonify({'message': '图片不存在'}), 404

    template = Template.query.filter_by(id=template_id, is_active=True).first()
    if not template:
        return jsonify({'message': '模板不存在'}), 404

    task_id = uuid.uuid4().hex
    task = Task(
        task_id=task_id,
        user_id=user_id,
        image_id=image_id,
        template_id=template_id,
        mode=mode,
        duration=duration,
        quality=quality,
        motion_intensity=motion_intensity,
        status='pending'
    )

    db.session.add(task)

    template.use_count += 1

    db.session.commit()

    submit_inference_task.delay(task_id)

    return jsonify({
        'message': '任务创建成功',
        'taskId': task_id,
        'task': task.to_dict()
    }), 201

@bp.route('', methods=['GET'])
@jwt_required()
def get_tasks():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 20, type=int)
    status = request.args.get('status', '')

    query = Task.query.filter_by(user_id=user_id)

    if status:
        query = query.filter_by(status=status)

    pagination = query.order_by(Task.created_at.desc())\
        .paginate(page=page, per_page=page_size, error_out=False)

    return jsonify({
        'data': [task.to_dict() for task in pagination.items],
        'total': pagination.total,
        'page': page,
        'pageSize': page_size,
        'pages': pagination.pages
    }), 200

@bp.route('/<task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.filter_by(task_id=task_id, user_id=user_id).first()

    if not task:
        return jsonify({'message': '任务不存在'}), 404

    return jsonify({'task': task.to_dict()}), 200

@bp.route('/<task_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.filter_by(task_id=task_id, user_id=user_id).first()

    if not task:
        return jsonify({'message': '任务不存在'}), 404

    if task.status not in ['pending', 'processing']:
        return jsonify({'message': '任务无法取消'}), 400

    task.status = 'cancelled'
    task.completed_at = datetime.utcnow()
    db.session.commit()

    return jsonify({'message': '任务已取消'}), 200

@bp.route('/<task_id>/retry', methods=['POST'])
@jwt_required()
def retry_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.filter_by(task_id=task_id, user_id=user_id).first()

    if not task:
        return jsonify({'message': '任务不存在'}), 404

    if task.status != 'failed':
        return jsonify({'message': '只能重试失败的任务'}), 400

    task.status = 'pending'
    task.progress = 0
    task.error_message = None
    task.started_at = None
    task.completed_at = None
    db.session.commit()

    submit_inference_task.delay(task_id)

    return jsonify({
        'message': '任务已重新提交',
        'task': task.to_dict()
    }), 200
