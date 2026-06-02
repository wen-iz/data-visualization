# -*- coding: utf-8 -*-
"""
    后台管理接口模块
    提供管理员登录、图表配置CRUD、智能生成图表数据、搜索过滤等功能
"""
import hashlib
import time
from flask import jsonify, request, session
from routes import admin_bp
from database import (
    get_admin_by_username,
    create_chart_config,
    get_all_chart_configs,
    get_chart_config_by_id,
    update_chart_config,
    delete_chart_config,
    fetch_all
)
from data_loader import data_loader


# ==================== 共享图表生成逻辑 ====================

FIELD_NAME_MAP = {
    'district': '市区',
    'community': '小区',
    'room_type': '户型',
    'orientation': '朝向',
    'floor': '楼层',
    'decoration': '装修情况',
    'elevator': '电梯',
    'area': '面积(㎡)',
    'price': '价格(万元)',
    'year': '年份'
}

NUMERIC_FIELDS = {'floor', 'area', 'price', 'year'}


def _do_generate_chart_data(x_field, y_field, chart_type):
    """共享的图表数据生成函数，供 admin 和 data 蓝图复用"""
    x_field_cn = FIELD_NAME_MAP.get(x_field, x_field)
    y_field_cn = FIELD_NAME_MAP.get(y_field, y_field)

    all_data = data_loader.get_data()
    is_count_mode = (y_field == 'count')

    x_groups = {}
    if not is_count_mode and y_field in NUMERIC_FIELDS:
        for row in all_data:
            x_val = row.get(x_field_cn, '未知')
            y_val = row.get(y_field_cn)
            if y_val is not None:
                try:
                    y_val = float(y_val)
                except (ValueError, TypeError):
                    continue
                if x_val not in x_groups:
                    x_groups[x_val] = []
                x_groups[x_val].append(y_val)
    else:
        for row in all_data:
            x_val = row.get(x_field_cn, '未知')
            if x_val not in x_groups:
                x_groups[x_val] = 0
            x_groups[x_val] += 1

    categories = []
    values = []
    for x_val, y_data in x_groups.items():
        categories.append(str(x_val))
        if isinstance(y_data, list):
            if chart_type in ('pie', 'rose'):
                values.append(round(sum(y_data), 2))
            else:
                values.append(round(sum(y_data) / len(y_data), 2))
        else:
            values.append(y_data)

    return {
        'categories': categories,
        'values': values,
        'x_field': x_field,
        'y_field': y_field,
        'chart_type': chart_type
    }


def _admin_required():
    """检查当前请求是否已通过管理员认证"""
    if not session.get('admin_logged_in'):
        return jsonify({
            'code': 401,
            'message': '请先登录管理员账号',
            'data': None
        }), 401
    return None


@admin_bp.route('/login', methods=['POST'])
def admin_login():
    """
        管理员登录接口
        请求方式: POST
        请求体: { username, password }
        默认账号: admin / 123456
    """
    try:
        body = request.get_json(force=True, silent=True)
        if not body:
            return jsonify({
                'code': 400,
                'message': '请求体不能为空',
                'data': None
            }), 400
    except Exception:
        return jsonify({
            'code': 400,
            'message': '请求体格式错误',
            'data': None
        }), 400

    username = body.get('username', '').strip()
    password = body.get('password', '').strip()

    if not username or not password:
        return jsonify({
            'code': 400,
            'message': '用户名和密码不能为空',
            'data': None
        }), 400

    admin = get_admin_by_username(username)
    if admin is None or password != admin['password']:
        return jsonify({
            'code': 401,
            'message': '用户名或密码错误',
            'data': None
        }), 401

    raw = f'admin_{admin["id"]}_{username}_{time.time()}'
    token = hashlib.sha256(raw.encode('utf-8')).hexdigest()

    session['admin_logged_in'] = True
    session['admin_username'] = username
    session['admin_id'] = admin['id']
    session['admin_token'] = token

    return jsonify({
        'code': 200,
        'message': '管理员登录成功',
        'data': {
            'token': token,
            'username': username,
            'adminId': admin['id']
        }
    })


@admin_bp.route('/logout', methods=['POST'])
def admin_logout():
    """管理员登出"""
    session.pop('admin_logged_in', None)
    session.pop('admin_username', None)
    session.pop('admin_id', None)
    session.pop('admin_token', None)

    return jsonify({
        'code': 200,
        'message': '登出成功',
        'data': None
    })


@admin_bp.route('/status', methods=['GET'])
def admin_status():
    """查询管理员登录状态"""
    return jsonify({
        'code': 200,
        'message': 'success',
        'data': {
            'logged_in': session.get('admin_logged_in', False),
            'username': session.get('admin_username'),
            'adminId': session.get('admin_id')
        }
    })


# ==================== 图表配置 CRUD 接口 ====================

@admin_bp.route('/charts', methods=['GET'])
def list_charts():
    """
        获取所有图表配置列表
        请求方式: GET
        URL: /api/admin/charts
    """
    auth_check = _admin_required()
    if auth_check:
        return auth_check

    charts = get_all_chart_configs()
    return jsonify({
        'code': 200,
        'message': 'success',
        'data': charts
    })


@admin_bp.route('/charts', methods=['POST'])
def add_chart():
    """
        新增一个图表配置
        请求方式: POST
        请求体: { title, chart_type, x_field, y_field, config?, description? }
        URL: /api/admin/charts
    """
    auth_check = _admin_required()
    if auth_check:
        return auth_check

    try:
        body = request.get_json(force=True, silent=True)
        if not body:
            return jsonify({'code': 400, 'message': '请求体不能为空', 'data': None}), 400
    except Exception:
        return jsonify({'code': 400, 'message': '请求体格式错误', 'data': None}), 400

    title = body.get('title', '').strip()
    chart_type = body.get('chart_type', '').strip()
    x_field = body.get('x_field', '').strip()
    y_field = body.get('y_field', '').strip()

    if not title:
        return jsonify({'code': 400, 'message': '图表标题不能为空', 'data': None}), 400
    if not chart_type:
        return jsonify({'code': 400, 'message': '图表类型不能为空', 'data': None}), 400
    if not x_field:
        return jsonify({'code': 400, 'message': 'X轴字段不能为空', 'data': None}), 400
    if not y_field:
        return jsonify({'code': 400, 'message': 'Y轴字段不能为空', 'data': None}), 400

    config = body.get('config', None)
    description = body.get('description', '').strip() or None

    chart_id = create_chart_config(title, chart_type, x_field, y_field, config, description)

    return jsonify({
        'code': 200,
        'message': '图表创建成功',
        'data': {'id': chart_id}
    })


@admin_bp.route('/charts/<int:chart_id>', methods=['PUT'])
def update_chart(chart_id):
    """
        根据 ID 修改某个图表的配置
        请求方式: PUT
        请求体: { title?, chart_type?, x_field?, y_field?, config?, description? }
        URL: /api/admin/charts/<id>
    """
    auth_check = _admin_required()
    if auth_check:
        return auth_check

    existing = get_chart_config_by_id(chart_id)
    if not existing:
        return jsonify({'code': 404, 'message': '图表不存在', 'data': None}), 404

    try:
        body = request.get_json(force=True, silent=True)
        if not body:
            return jsonify({'code': 400, 'message': '请求体不能为空', 'data': None}), 400
    except Exception:
        return jsonify({'code': 400, 'message': '请求体格式错误', 'data': None}), 400

    title = body.get('title')
    chart_type = body.get('chart_type')
    x_field = body.get('x_field')
    y_field = body.get('y_field')
    config = body.get('config')
    description = body.get('description')

    if title is not None:
        title = title.strip()
    if chart_type is not None:
        chart_type = chart_type.strip()
    if x_field is not None:
        x_field = x_field.strip()
    if y_field is not None:
        y_field = y_field.strip()

    rowcount = update_chart_config(
        chart_id,
        title=title,
        chart_type=chart_type,
        x_field=x_field,
        y_field=y_field,
        config=config,
        description=description
    )

    return jsonify({
        'code': 200,
        'message': '图表更新成功' if rowcount > 0 else '没有字段被修改',
        'data': None
    })


@admin_bp.route('/charts/<int:chart_id>', methods=['DELETE'])
def delete_chart(chart_id):
    """
        根据 ID 删除某个图表配置
        请求方式: DELETE
        URL: /api/admin/charts/<id>
    """
    auth_check = _admin_required()
    if auth_check:
        return auth_check

    existing = get_chart_config_by_id(chart_id)
    if not existing:
        return jsonify({'code': 404, 'message': '图表不存在', 'data': None}), 404

    delete_chart_config(chart_id)

    return jsonify({
        'code': 200,
        'message': '图表删除成功',
        'data': None
    })


# ==================== 智能生成图表数据接口 ====================

@admin_bp.route('/charts/generate', methods=['POST'])
def generate_chart_data():
    """
        智能生成图表数据：根据选择的 X 轴字段、Y 轴字段和图表类型，
        从 house_data 表中查询聚合数据，返回可用于渲染图表的数据
        请求方式: POST
        请求体: { x_field, y_field, chart_type }
        URL: /api/admin/charts/generate
    """
    auth_check = _admin_required()
    if auth_check:
        return auth_check

    try:
        body = request.get_json(force=True, silent=True)
        if not body:
            return jsonify({'code': 400, 'message': '请求体不能为空', 'data': None}), 400
    except Exception:
        return jsonify({'code': 400, 'message': '请求体格式错误', 'data': None}), 400

    x_field = body.get('x_field', '').strip()
    y_field = body.get('y_field', '').strip()
    chart_type = body.get('chart_type', '').strip()

    if not x_field:
        return jsonify({'code': 400, 'message': 'X轴字段不能为空', 'data': None}), 400
    if not y_field:
        return jsonify({'code': 400, 'message': 'Y轴字段不能为空', 'data': None}), 400

    chart_data = _do_generate_chart_data(x_field, y_field, chart_type)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': chart_data
    })


# ==================== 获取 house_data 字段信息 ====================

@admin_bp.route('/charts/fields', methods=['GET'])
def get_chart_fields():
    """
        获取可用于图表的 house_data 表字段列表
        供前端下拉选择 X 轴和 Y 轴字段
    """
    auth_check = _admin_required()
    if auth_check:
        return auth_check

    fields = [
        {'value': 'district', 'label': '市区', 'type': 'text'},
        {'value': 'room_type', 'label': '户型', 'type': 'text'},
        {'value': 'orientation', 'label': '朝向', 'type': 'text'},
        {'value': 'decoration', 'label': '装修情况', 'type': 'text'},
        {'value': 'elevator', 'label': '电梯', 'type': 'text'},
        {'value': 'count', 'label': '计数（按数量统计）', 'type': 'count'},
        {'value': 'floor', 'label': '楼层', 'type': 'number'},
        {'value': 'area', 'label': '面积(㎡)', 'type': 'number'},
        {'value': 'price', 'label': '价格(万元)', 'type': 'number'},
        {'value': 'year', 'label': '年份', 'type': 'number'}
    ]

    chart_types = [
        {'value': 'bar', 'label': '柱状图'},
        {'value': 'line', 'label': '折线图'},
        {'value': 'pie', 'label': '饼图'},
        {'value': 'rose', 'label': '玫瑰图'},
        {'value': 'wordcloud', 'label': '词云图'},
        {'value': 'scatter', 'label': '散点图'},
        {'value': 'area', 'label': '面积图'},
        {'value': 'radar', 'label': '雷达图'}
    ]

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': {
            'fields': fields,
            'chart_types': chart_types
        }
    })


# ==================== 搜索图表数据接口 ====================

@admin_bp.route('/charts/search', methods=['GET'])
def search_chart_data():
    """
        搜索图表数据：返回完整图表数据，并标记哪些 X 轴项匹配关键词
        前端据此渲染完整图表，匹配项高亮，非匹配项灰化
        请求方式: GET
        参数: keyword (str): 搜索关键词
        URL: /api/admin/charts/search?keyword=海淀
    """
    auth_check = _admin_required()
    if auth_check:
        return auth_check

    keyword = request.args.get('keyword', '').strip()
    if not keyword:
        return jsonify({'code': 400, 'message': '搜索关键词不能为空', 'data': None}), 400

    charts = get_all_chart_configs()
    data = data_loader.get_data()

    results = []

    for chart in charts:
        x_field = chart.get('x_field', '')
        y_field = chart.get('y_field', '')
        chart_type = chart.get('chart_type', 'bar')

        x_field_cn = FIELD_NAME_MAP.get(x_field, x_field)
        y_field_cn = FIELD_NAME_MAP.get(y_field, y_field)

        is_count_mode = (y_field == 'count')

        x_aggregated = {}
        if not is_count_mode and y_field in NUMERIC_FIELDS:
            for row in data:
                x_val = str(row.get(x_field_cn, ''))
                y_val = row.get(y_field_cn)
                if y_val is not None:
                    try:
                        y_val = float(y_val)
                    except (ValueError, TypeError):
                        continue
                    if x_val not in x_aggregated:
                        x_aggregated[x_val] = []
                    x_aggregated[x_val].append(y_val)
        else:
            for row in data:
                x_val = str(row.get(x_field_cn, ''))
                if x_val not in x_aggregated:
                    x_aggregated[x_val] = 0
                x_aggregated[x_val] += 1

        if not x_aggregated:
            continue

        categories = []
        values = []
        matched = []
        matched_any = False

        for x_val, y_data in x_aggregated.items():
            categories.append(x_val)
            if isinstance(y_data, list):
                if chart_type in ('pie', 'rose'):
                    values.append(round(sum(y_data), 2))
                else:
                    values.append(round(sum(y_data) / len(y_data), 2))
            else:
                values.append(y_data)

            is_match = keyword in x_val
            matched.append(is_match)
            if is_match:
                matched_any = True

        if not matched_any:
            continue

        results.append({
            'chart_id': chart['id'],
            'title': chart['title'],
            'chart_type': chart_type,
            'x_field': x_field,
            'y_field': y_field,
            'categories': categories,
            'values': values,
            'matched': matched
        })

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': results
    })
