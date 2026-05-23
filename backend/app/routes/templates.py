from flask import Blueprint, request, jsonify, current_app, send_file
from flask_jwt_extended import jwt_required
from app import db
from app.models import Template, TemplateCategory
import os

bp = Blueprint('templates', __name__, url_prefix='/api/templates')

@bp.route('/categories', methods=['GET'])
def get_categories():
    categories = TemplateCategory.query.filter_by().order_by(TemplateCategory.sort_order).all()
    return jsonify({
        'data': [cat.to_dict() for cat in categories]
    }), 200

@bp.route('', methods=['GET'])
def get_templates():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 12, type=int)
    category = request.args.get('category', type=int)
    keyword = request.args.get('keyword', '')

    query = Template.query.filter_by(is_active=True)

    if category:
        query = query.filter_by(category_id=category)

    if keyword:
        query = query.filter(Template.name.contains(keyword) | Template.description.contains(keyword))

    pagination = query.order_by(Template.use_count.desc(), Template.created_at.desc())\
        .paginate(page=page, per_page=page_size, error_out=False)

    return jsonify({
        'data': [tpl.to_dict() for tpl in pagination.items],
        'total': pagination.total,
        'page': page,
        'pageSize': page_size,
        'pages': pagination.pages
    }), 200

@bp.route('/<int:template_id>', methods=['GET'])
def get_template(template_id):
    template = Template.query.get(template_id)

    if not template or not template.is_active:
        return jsonify({'message': '模板不存在'}), 404

    template.view_count += 1
    db.session.commit()

    return jsonify({
        'template': template.to_dict()
    }), 200

@bp.route('/<int:template_id>/skeleton', methods=['GET'])
def get_template_skeleton(template_id):
    template = Template.query.get(template_id)

    if not template or not template.is_active:
        return jsonify({'message': '模板不存在'}), 404

    if not template.skeleton_path or not os.path.exists(template.skeleton_path):
        return jsonify({'message': '骨骼数据不存在'}), 404

    return send_file(template.skeleton_path, mimetype='application/json')

@bp.route('/<int:template_id>/thumbnail', methods=['GET'])
def get_template_thumbnail(template_id):
    template = Template.query.get(template_id)

    if not template:
        return jsonify({'message': '模板不存在'}), 404

    thumbnail_path = template.thumbnail_path
    if not thumbnail_path or not os.path.exists(thumbnail_path):
        return jsonify({'message': '缩略图不存在'}), 404

    return send_file(thumbnail_path, mimetype='image/jpeg')
