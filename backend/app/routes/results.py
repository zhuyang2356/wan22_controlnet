from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Result
import os

bp = Blueprint('results', __name__, url_prefix='/api/results')

@bp.route('', methods=['GET'])
@jwt_required()
def get_results():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 20, type=int)

    pagination = Result.query.filter_by(user_id=user_id)\
        .order_by(Result.created_at.desc())\
        .paginate(page=page, per_page=page_size, error_out=False)

    return jsonify({
        'data': [r.to_dict() for r in pagination.items],
        'total': pagination.total,
        'page': page,
        'pageSize': page_size,
        'pages': pagination.pages
    }), 200

@bp.route('/<int:result_id>', methods=['GET'])
@jwt_required()
def get_result(result_id):
    user_id = get_jwt_identity()
    result = Result.query.filter_by(id=result_id, user_id=user_id).first()

    if not result:
        return jsonify({'message': '结果不存在'}), 404

    return jsonify({'result': result.to_dict()}), 200

@bp.route('/<int:result_id>/video', methods=['GET'])
@jwt_required()
def get_result_video(result_id):
    user_id = get_jwt_identity()
    result = Result.query.filter_by(id=result_id, user_id=user_id).first()

    if not result or not result.video_path:
        return jsonify({'message': '视频不存在'}), 404

    if not os.path.exists(result.video_path):
        return jsonify({'message': '视频文件不存在'}), 404

    return send_file(result.video_path, mimetype='video/mp4', as_attachment=False)

@bp.route('/<int:result_id>/thumbnail', methods=['GET'])
@jwt_required()
def get_result_thumbnail(result_id):
    user_id = get_jwt_identity()
    result = Result.query.filter_by(id=result_id, user_id=user_id).first()

    if not result or not result.thumbnail_path:
        return jsonify({'message': '缩略图不存在'}), 404

    if not os.path.exists(result.thumbnail_path):
        return jsonify({'message': '缩略图文件不存在'}), 404

    return send_file(result.thumbnail_path, mimetype='image/jpeg')

@bp.route('/<int:result_id>', methods=['DELETE'])
@jwt_required()
def delete_result(result_id):
    user_id = get_jwt_identity()
    result = Result.query.filter_by(id=result_id, user_id=user_id).first()

    if not result:
        return jsonify({'message': '结果不存在'}), 404

    try:
        if os.path.exists(result.video_path):
            os.remove(result.video_path)
        if result.thumbnail_path and os.path.exists(result.thumbnail_path):
            os.remove(result.thumbnail_path)

        db.session.delete(result)
        db.session.commit()

        return jsonify({'message': '删除成功'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'删除失败: {str(e)}'}), 500
