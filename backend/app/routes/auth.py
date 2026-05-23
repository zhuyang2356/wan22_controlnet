from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db
from app.models import User
from datetime import datetime
import re

bp = Blueprint('auth', __name__, url_prefix='/api/auth')

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_username(username):
    return 3 <= len(username) <= 20 and re.match(r'^[a-zA-Z0-9_]+$', username)

@bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    if not data:
        return jsonify({'message': '请求数据不能为空'}), 400

    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not username or not email or not password:
        return jsonify({'message': '用户名、邮箱和密码不能为空'}), 400

    if not validate_username(username):
        return jsonify({'message': '用户名长度3-20个字符，只能包含字母、数字和下划线'}), 400

    if not validate_email(email):
        return jsonify({'message': '请输入有效的邮箱地址'}), 400

    if len(password) < 6:
        return jsonify({'message': '密码至少6位'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'message': '用户名已存在'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'message': '邮箱已被注册'}), 400

    user = User(username=username, email=email)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return jsonify({
        'message': '注册成功',
        'user': user.to_dict()
    }), 201

@bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data:
        return jsonify({'message': '请求数据不能为空'}), 400

    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return jsonify({'message': '用户名和密码不能为空'}), 400

    user = User.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return jsonify({'message': '用户名或密码错误'}), 401

    if not user.is_active:
        return jsonify({'message': '账号已被禁用'}), 403

    user.last_login = datetime.utcnow()
    db.session.commit()

    access_token = create_access_token(identity=user.id)

    return jsonify({
        'message': '登录成功',
        'token': access_token,
        'user': user.to_dict()
    }), 200

@bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    return jsonify({'message': '退出登录成功'}), 200

@bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'message': '用户不存在'}), 404

    return jsonify({'user': user.to_dict()}), 200

@bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'message': '用户不存在'}), 404

    data = request.get_json()

    if 'email' in data:
        new_email = data['email'].strip().lower()
        if new_email != user.email:
            if User.query.filter_by(email=new_email).first():
                return jsonify({'message': '邮箱已被使用'}), 400
            user.email = new_email

    if 'password' in data:
        if len(data['password']) < 6:
            return jsonify({'message': '密码至少6位'}), 400
        user.set_password(data['password'])

    if 'avatarUrl' in data:
        user.avatar_url = data['avatarUrl']

    db.session.commit()

    return jsonify({
        'message': '更新成功',
        'user': user.to_dict()
    }), 200
