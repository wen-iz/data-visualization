# -*- coding: utf-8 -*-
"""
    登录认证接口模块
    提供基于数据库的用户登录验证，支持多用户体系
    管理员账号：admin / 123456（通过 database.sql 预置）
"""
import hashlib
import time
from flask import jsonify, request, session
from routes import auth_bp
from database import get_user_by_username


@auth_bp.route('/login', methods=['POST'])
def login():
    """
        用户登录接口（数据库验证）
        请求方式: POST
        请求体 (JSON):
            username (str): 用户名
            password (str): 密码
        成功响应:
            code: 200, message: "登录成功", data: { token, username, userId }
        失败响应:
            code: 401, message: "用户名或密码错误", data: null
        URL: /api/auth/login
    """
    # 获取请求体中的 JSON 数据
    try:
        body = request.get_json(force=True, silent=True)
        if not body:
            return jsonify({
                'code': 400,
                'message': '请求体不能为空，请传入 JSON 格式数据',
                'data': None
            }), 400
    except Exception:
        return jsonify({
            'code': 400,
            'message': '请求体格式错误，请使用 JSON 格式',
            'data': None
        }), 400

    # 获取用户名和密码
    username = body.get('username', '').strip() if body else ''
    password = body.get('password', '').strip() if body else ''

    # 校验必填字段
    if not username or not password:
        return jsonify({
            'code': 400,
            'message': '用户名和密码不能为空',
            'data': None
        }), 400

    # 从数据库查询用户信息
    user = get_user_by_username(username)

    # 用户不存在或密码不匹配
    if user is None or password != user['password']:
        return jsonify({
            'code': 401,
            'message': '用户名或密码错误',
            'data': None
        }), 401

    # 登录成功，生成简单的身份令牌
    # 使用时间戳 + 用户名 + 用户ID 生成 token（生产环境应使用 JWT）
    raw = f'{username}_{user["id"]}_{time.time()}'
    token = hashlib.sha256(raw.encode('utf-8')).hexdigest()

    # 将登录状态存入 session
    session['username'] = username
    session['user_id'] = user['id']
    session['logged_in'] = True

    return jsonify({
        'code': 200,
        'message': '登录成功',
        'data': {
            'token': token,
            'username': username,
            'userId': user['id']
        }
    })


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """
        用户登出接口
        请求方式: POST
        请求体: 无（可选传 token）
        成功响应:
            code: 200, message: "登出成功", data: null
        URL: /api/auth/logout
    """
    # 清除 session 中的登录状态
    session.pop('username', None)
    session.pop('user_id', None)
    session.pop('logged_in', None)

    return jsonify({
        'code': 200,
        'message': '登出成功',
        'data': None
    })


@auth_bp.route('/status', methods=['GET'])
def login_status():
    """
        查询当前登录状态
        请求方式: GET
        成功响应:
            code: 200, data: { logged_in: bool, username: str|null, userId: int|null }
        URL: /api/auth/status
    """
    username = session.get('username')
    user_id = session.get('user_id')
    logged_in = session.get('logged_in', False)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': {
            'logged_in': logged_in,
            'username': username,
            'userId': user_id
        }
    })
