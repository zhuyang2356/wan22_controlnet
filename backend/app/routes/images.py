from flask import Blueprint, request, jsonify, current_app, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Image
from werkzeug.utils import secure_filename
import os
import uuid
import hashlib
from PIL import Image as PILImage
from datetime import datetime

bp = Blueprint('images', __name__, url_prefix='/api/images')

def allowed_file(filename, allowed_extensions):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

def get_file_extension(filename):
    return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''

def calculate_file_md5(filepath):
    hash_md5 = hashlib.md5()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def process_image(file_path):
    img = PILImage.open(file_path)
    width, height = img.size

    face_detected = False
    face_coords = None

    try:
        import cv2
        cv2_img = cv2.imread(file_path)
        gray = cv2.cvtColor(cv2_img, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)

        if len(faces) > 0:
            face_detected = True
            x, y, w, h = faces[0]
            face_coords = {'x': int(x), 'y': int(y), 'width': int(w), 'height': int(h)}
    except Exception as e:
        print(f"Face detection error: {e}")

    return {
        'width': width,
        'height': height,
        'has_face': face_detected,
        'face_coords': face_coords
    }

def create_thumbnail(file_path, thumbnail_path, max_size=(200, 200)):
    img = PILImage.open(file_path)
    img.thumbnail(max_size, PILImage.Resampling.LANCZOS)
    img.save(thumbnail_path, quality=85)

@bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_image():
    user_id = get_jwt_identity()

    if 'file' not in request.files:
        return jsonify({'message': '没有文件上传'}), 400

    file = request.files['file']
    client_md5 = request.form.get('md5', '')

    if file.filename == '':
        return jsonify({'message': '请选择文件'}), 400

    if not allowed_file(file.filename, current_app.config['IMAGE_EXTENSIONS']):
        return jsonify({'message': '不支持的文件格式，请上传JPG或PNG图片'}), 400

    if file.content_length and file.content_length > current_app.config['MAX_CONTENT_LENGTH']:
        return jsonify({'message': '文件大小超过限制（最大30MB）'}), 400

    existing_image = None
    if client_md5:
        existing_image = Image.query.filter_by(
            user_id=user_id,
            md5_hash=client_md5
        ).first()

        if existing_image and os.path.exists(existing_image.file_path):
            return jsonify({
                'message': '秒传成功',
                'imageId': existing_image.id,
                'previewUrl': f'/api/images/{existing_image.id}/preview',
                'info': {
                    'width': existing_image.width,
                    'height': existing_image.height,
                    'hasFace': existing_image.has_face
                }
            }), 200

    filename = secure_filename(file.filename)
    ext = get_file_extension(filename)
    unique_filename = f"{uuid.uuid4().hex}.{ext}"
    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)

    file.save(file_path)

    try:
        file_size = os.path.getsize(file_path)
        image_info = process_image(file_path)

        thumbnail_filename = f"thumb_{unique_filename}"
        thumbnail_path = os.path.join(current_app.config['UPLOAD_FOLDER'], thumbnail_filename)
        create_thumbnail(file_path, thumbnail_path)

        if client_md5:
            file_md5 = client_md5
        else:
            file_md5 = calculate_file_md5(file_path)

        image = Image(
            user_id=user_id,
            filename=unique_filename,
            original_filename=filename,
            file_path=file_path,
            thumbnail_path=thumbnail_path,
            file_size=file_size,
            md5_hash=file_md5,
            **image_info
        )

        db.session.add(image)
        db.session.commit()

        return jsonify({
            'message': '上传成功',
            'imageId': image.id,
            'previewUrl': f'/api/images/{image.id}/preview',
            'info': {
                'width': image.width,
                'height': image.height,
                'hasFace': image.has_face
            }
        }), 201

    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        return jsonify({'message': f'上传失败: {str(e)}'}), 500

@bp.route('', methods=['GET'])
@jwt_required()
def get_images():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 20, type=int)
    page_size = min(page_size, 100)

    pagination = Image.query.filter_by(user_id=user_id)\
        .order_by(Image.created_at.desc())\
        .paginate(page=page, per_page=page_size, error_out=False)

    return jsonify({
        'data': [img.to_dict() for img in pagination.items],
        'total': pagination.total,
        'page': page,
        'pageSize': page_size,
        'pages': pagination.pages
    }), 200

@bp.route('/<int:image_id>', methods=['GET'])
@jwt_required()
def get_image(image_id):
    user_id = get_jwt_identity()
    image = Image.query.filter_by(id=image_id, user_id=user_id).first()

    if not image:
        return jsonify({'message': '图片不存在'}), 404

    return jsonify({'image': image.to_dict()}), 200

@bp.route('/<int:image_id>', methods=['DELETE'])
@jwt_required()
def delete_image(image_id):
    user_id = get_jwt_identity()
    image = Image.query.filter_by(id=image_id, user_id=user_id).first()

    if not image:
        return jsonify({'message': '图片不存在'}), 404

    try:
        if os.path.exists(image.file_path):
            os.remove(image.file_path)
        if image.thumbnail_path and os.path.exists(image.thumbnail_path):
            os.remove(image.thumbnail_path)

        db.session.delete(image)
        db.session.commit()

        return jsonify({'message': '删除成功'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'删除失败: {str(e)}'}), 500

@bp.route('/<int:image_id>/preview', methods=['GET'])
def get_image_preview(image_id):
    image = Image.query.get(image_id)

    if not image or not os.path.exists(image.file_path):
        return jsonify({'message': '图片不存在'}), 404

    return send_file(
        image.file_path,
        mimetype=f'image/{get_file_extension(image.filename)}'
    )

@bp.route('/<int:image_id>/thumbnail', methods=['GET'])
def get_image_thumbnail(image_id):
    image = Image.query.get(image_id)

    if not image or not image.thumbnail_path or not os.path.exists(image.thumbnail_path):
        return jsonify({'message': '缩略图不存在'}), 404

    return send_file(image.thumbnail_path, mimetype='image/jpeg')
