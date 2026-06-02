# -*- coding: utf-8 -*-
"""
    数据查询接口模块
    提供分页列表查询、多条件筛选、筛选选项获取等 API
"""
from flask import jsonify, request
from routes import data_bp
from data_loader import data_loader
from database import fetch_all, get_all_chart_configs
from config import (
    FILTERABLE_FIELDS, NUMERIC_FIELDS,
    DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE,
    DATA_FIELDS
)


def _get_data():
    """获取全部数据的快捷方法"""
    return data_loader.get_data()


def _apply_filters(data, filters):
    """
        根据筛选条件过滤数据
        支持两种筛选方式：
        1. 精确匹配：字段值等于给定值（如市区=朝阳）
        2. 范围查询：字段名_min / 字段名_max（如价格(万元)_min=300）
        参数：
            data: 原始数据列表
            filters: 请求中的查询参数字典
        返回：
            list: 过滤后的数据列表
    """
    filtered = data

    # 精确匹配筛选
    for field in FILTERABLE_FIELDS:
        value = filters.get(field)
        if value:
            filtered = [item for item in filtered if item.get(field) == value]

    # 范围筛选（数值型字段）
    for field in NUMERIC_FIELDS:
        # 最小值筛选
        min_key = f'{field}_min'
        min_value = filters.get(min_key)
        if min_value is not None and min_value != '':
            try:
                min_val = float(min_value)
                filtered = [
                    item for item in filtered
                    if item.get(field) is not None and item[field] >= min_val
                ]
            except ValueError:
                pass

        # 最大值筛选
        max_key = f'{field}_max'
        max_value = filters.get(max_key)
        if max_value is not None and max_value != '':
            try:
                max_val = float(max_value)
                filtered = [
                    item for item in filtered
                    if item.get(field) is not None and item[field] <= max_val
                ]
            except ValueError:
                pass

    # 关键词搜索（匹配小区名称）
    keyword = filters.get('keyword')
    if keyword:
        keyword_lower = keyword.strip().lower()
        filtered = [
            item for item in filtered
            if item.get('小区') and keyword_lower in str(item['小区']).lower()
        ]

    return filtered


# ==================== 数据列表接口（分页 + 筛选） ====================
@data_bp.route('/list', methods=['GET'])
def get_data_list():
    """
        获取房源数据列表，支持分页和多条件筛选
        请求参数：
            page (int): 页码，默认 1
            page_size (int): 每页条数，默认 20，最大 200
            市区 (str): 精确匹配市区
            户型 (str): 精确匹配户型
            朝向 (str): 精确匹配朝向
            装修情况 (str): 精确匹配装修情况
            电梯 (str): 精确匹配电梯（有电梯/无电梯）
            价格(万元)_min (float): 最低价格
            价格(万元)_max (float): 最高价格
            面积(㎡)_min (float): 最小面积
            面积(㎡)_max (float): 最大面积
            年份_min (int): 最早年份
            年份_max (int): 最晚年份
            楼层_min (int): 最低楼层
            楼层_max (int): 最高楼层
            keyword (str): 小区名称关键词搜索
        URL: /api/data/list
    """
    # 获取请求参数
    filters = request.args.to_dict()

    # 分页参数处理
    try:
        page = max(1, int(filters.pop('page', 1)))
    except (ValueError, TypeError):
        page = 1

    try:
        page_size = int(filters.pop('page_size', DEFAULT_PAGE_SIZE))
        page_size = min(page_size, MAX_PAGE_SIZE)  # 限制最大每页条数
        page_size = max(1, page_size)
    except (ValueError, TypeError):
        page_size = DEFAULT_PAGE_SIZE

    # 获取全量数据并应用筛选条件
    all_data = _get_data()
    filtered_data = _apply_filters(all_data, filters)

    # 分页计算
    total = len(filtered_data)
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    # 切片获取当前页数据
    start = (page - 1) * page_size
    end = start + page_size
    page_data = filtered_data[start:end]

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': {
            'list': page_data,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total': total,
                'total_pages': total_pages,
                'has_next': page < total_pages,
                'has_prev': page > 1
            }
        }
    })


# ==================== 筛选选项接口 ====================
@data_bp.route('/filters', methods=['GET'])
def get_filter_options():
    """
        获取所有可用的筛选下拉选项
        返回每个可筛选字段的所有可选值及其数量
        这样前端可以直接渲染下拉框，无需硬编码选项
        URL: /api/data/filters
    """
    all_data = _get_data()
    result = {}

    # 为每个可筛选字段收集所有不同值
    for field in FILTERABLE_FIELDS:
        options = {}
        for item in all_data:
            value = item.get(field)
            if value is not None and value != '':
                str_value = str(value)
                options[str_value] = options.get(str_value, 0) + 1

        # 转换为列表并排序
        options_list = [
            {'label': f'{name} ({count})', 'value': name, 'count': count}
            for name, count in sorted(options.items(), key=lambda x: -x[1])
        ]
        result[field] = options_list

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': result
    })


# ==================== 数据 Schema 接口（供 AI 助手读取数据结构） ====================
@data_bp.route('/schema', methods=['GET'])
def get_data_schema():
    """
        返回数据库表结构和少量样本数据
        供前端AI助手使用，帮助AI理解数据结构
        返回前5行样本数据，不返回全部数据以节省Token
        URL: /api/data/schema
    """
    try:
        # 从数据库获取前5行样本数据
        sample_rows = fetch_all(
            """SELECT
                   district   as '市区',
                   community  as '小区',
                   room_type  as '户型',
                   orientation as '朝向',
                   floor      as '楼层',
                   decoration as '装修情况',
                   elevator   as '电梯',
                   area       as '面积(㎡)',
                   price      as '价格(万元)',
                   year       as '年份'
               FROM house_data
               LIMIT 5"""
        )

        return jsonify({
            'code': 200,
            'message': 'success',
            'data': {
                'columns': DATA_FIELDS,          # 表头字段列表
                'columnDescriptions': {           # 字段含义描述
                    '市区': '二手房所在市区，如朝阳、海淀等',
                    '小区': '小区名称',
                    '户型': '房屋户型，如2室1厅、3室2厅等',
                    '朝向': '房屋朝向，如南北、南、东西等',
                    '楼层': '房屋所在楼层数',
                    '装修情况': '装修情况，如精装、简装、毛坯等',
                    '电梯': '是否有电梯，有电梯或无电梯',
                    '面积(㎡)': '房屋面积，单位平方米',
                    '价格(万元)': '房屋总价，单位万元',
                    '年份': '房屋建成年份'
                },
                'sampleData': sample_rows,        # 样本数据（最多5行）
                'totalCount': data_loader.get_total_count()  # 数据总数
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'读取数据失败: {str(e)}',
            'data': None
        }), 500


# ==================== 公开图表数据生成接口（无需管理员认证） ====================
@data_bp.route('/charts/generate', methods=['POST'])
def generate_chart_data_public():
    """
        智能生成图表数据（公开接口，供 Dashboard 使用）
        请求方式: POST
        请求体: { x_field, y_field, chart_type }
        URL: /api/data/charts/generate
    """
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

    from routes.admin import _do_generate_chart_data
    chart_data = _do_generate_chart_data(x_field, y_field, chart_type)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': chart_data
    })


# ==================== 公开图表配置接口（无需管理员认证） ====================
@data_bp.route('/charts', methods=['GET'])
def get_public_chart_configs():
    """
        获取所有图表配置列表（公开接口，无需管理员认证）
        供 Dashboard 大屏动态渲染图表
        URL: /api/data/charts
    """
    charts = get_all_chart_configs()
    return jsonify({
        'code': 200,
        'message': 'success',
        'data': charts
    })
