from celery import Task
from app import celery, db
from app.models import Task as TaskModel, Result, Image, Template
from flask_socketio import SocketIO
import requests
import os
import json
import time
from datetime import datetime

socketio = SocketIO(message_queue=os.environ.get('REDIS_URL', 'redis://localhost:6379/0'))

@celery.task(bind=True, max_retries=3)
def submit_inference_task(self, task_id):
    task = TaskModel.query.filter_by(task_id=task_id).first()
    if not task:
        return {'error': 'Task not found'}

    if task.status == 'cancelled':
        return {'status': 'cancelled'}

    try:
        task.status = 'processing'
        task.started_at = datetime.utcnow()
        task.progress = 5
        db.session.commit()

        emit_progress(task.task_id, 10, '正在准备数据...')

        image = task.image
        template = task.template

        if not image or not template:
            raise ValueError('Image or template not found')

        image_path = image.file_path
        skeleton_path = template.skeleton_path

        if not os.path.exists(image_path):
            raise ValueError('Image file not found')

        if not skeleton_path or not os.path.exists(skeleton_path):
            raise ValueError('Skeleton data not found')

        with open(skeleton_path, 'r') as f:
            skeleton_data = json.load(f)

        emit_progress(task.task_id, 20, '正在加载模型...')

        inference_service_url = os.environ.get('INFERENCE_SERVICE_URL', 'http://localhost:8000')

        payload = {
            'task_id': task_id,
            'image_path': image_path,
            'skeleton_data': skeleton_data,
            'mode': task.mode,
            'duration': task.duration,
            'quality': task.quality,
            'motion_intensity': task.motion_intensity
        }

        emit_progress(task.task_id, 30, '正在生成视频...')

        max_retries = 3
        retry_count = 0

        while retry_count < max_retries:
            try:
                response = requests.post(
                    f'{inference_service_url}/infer',
                    json=payload,
                    timeout=600
                )

                if response.status_code == 200:
                    result_data = response.json()
                    break
                else:
                    retry_count += 1
                    if retry_count >= max_retries:
                        raise Exception(f'Inference failed: {response.text}')
                    time.sleep(5)

            except requests.exceptions.RequestException as e:
                retry_count += 1
                if retry_count >= max_retries:
                    raise Exception(f'Inference service unavailable: {str(e)}')
                time.sleep(5)

        emit_progress(task.task_id, 80, '正在保存结果...')

        output_path = result_data.get('video_path')
        if not output_path or not os.path.exists(output_path):
            raise ValueError('Output video not found')

        result = Result(
            task_id=task.id,
            user_id=task.user_id,
            video_path=output_path,
            video_size=os.path.getsize(output_path),
            duration=result_data.get('duration', task.duration),
            width=result_data.get('width', 1280),
            height=result_data.get('height', 720),
            quality=task.quality
        )

        thumbnail_path = result_data.get('thumbnail_path')
        if thumbnail_path and os.path.exists(thumbnail_path):
            result.thumbnail_path = thumbnail_path

        db.session.add(result)
        task.result_id = result.id
        task.status = 'success'
        task.progress = 100
        task.completed_at = datetime.utcnow()
        db.session.commit()

        emit_complete(task.task_id, result.to_dict()['videoUrl'])

        return {'status': 'success', 'result_id': result.id}

    except Exception as e:
        task.status = 'failed'
        task.error_message = str(e)
        task.completed_at = datetime.utcnow()
        db.session.commit()

        emit_error(task.task_id, str(e))

        raise self.retry(exc=e, countdown=60)

def emit_progress(task_id, progress, message):
    try:
        socketio.emit('progress', {
            'taskId': task_id,
            'progress': progress,
            'message': message
        }, namespace='/ws')
    except Exception as e:
        print(f'Socket emit error: {e}')

def emit_complete(task_id, video_url):
    try:
        socketio.emit('complete', {
            'taskId': task_id,
            'videoUrl': video_url
        }, namespace='/ws')
    except Exception as e:
        print(f'Socket emit error: {e}')

def emit_error(task_id, error_message):
    try:
        socketio.emit('error', {
            'taskId': task_id,
            'message': error_message
        }, namespace='/ws')
    except Exception as e:
        print(f'Socket emit error: {e}')
