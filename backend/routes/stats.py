# -*- coding: utf-8 -*-
"""
    数据统计接口模块
    提供数据总览、各维度分布统计等聚合类 API
"""
from collections import Counter, defaultdict
from flask import jsonify
from routes import stats_bp
from data_loader import data_loader
from config import (
    PRICE_RANGES, AREA_RANGES, FLOOR_RANGES, YEAR_RANGES
)


def _get_data():
    """获取全部数据的快捷方法"""
    return data_loader.get_data()


def _calculate_range_distribution(data, field, ranges):
    """
        通用区间分布计算函数
        参数：
            data: 数据列表
            field: 要统计的数值型字段名
            ranges: 区间配置列表，格式为 [(min, max, label), ...]
        返回：
            list[dict]: 每个区间的计数和标签
    """
    result = []
    for r_min, r_max, label in ranges:
        if r_max == float('inf'):
            count = sum(1 for item in data if item.get(field) is not None and item[field] >= r_min)
        else:
            count = sum(1 for item in data if item.get(field) is not None and r_min <= item[field] < r_max)
        result.append({
            'label': label,
            'min': r_min if r_min != float('inf') else None,
            'max': None if r_max == float('inf') else r_max,
            'count': count
        })
    return result


def _calculate_avg(data, field):
    """
        计算指定字段的平均值（忽略 None 值）
        参数：
            data: 数据列表
            field: 字段名
        返回：
            float: 平均值，保留两位小数
    """
    values = [item[field] for item in data if item.get(field) is not None]
    if not values:
        return 0
    return round(sum(values) / len(values), 2)


def _distribution_counter(data, field, top_n=20):
    """
        统计指定字段的频次分布
        参数：
            data: 数据列表中符合条件的子集
            field: 字段名
            top_n: 返回前N个（默认20）
        返回：
            list[dict]: 按数量降序排列的分布结果
    """
    counter = Counter()
    for item in data:
        value = item.get(field)
        if value is not None and value != '':
            counter[str(value)] += 1

    # 按数量降序排列，取前 top_n
    sorted_items = counter.most_common(top_n)
    return [{'name': name, 'count': count} for name, count in sorted_items]


# ==================== 数据总览接口 ====================
@stats_bp.route('/summary', methods=['GET'])
def get_summary():
    """
        获取数据总览信息
        返回：总条数、平均价格、平均面积、各市区房源数等核心指标
        URL: /api/stats/summary
    """
    data = _get_data()  # 全部数据
    total = len(data)

    # 统计各市区数量
    district_counter = Counter(
        item['市区'] for item in data if item.get('市区')
    )

    # 统计电梯分布
    elevator_counter = Counter(
        item['电梯'] for item in data if item.get('电梯')
    )

    # 统计装修情况分布
    decoration_counter = Counter(
        item['装修情况'] for item in data if item.get('装修情况')
    )

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': {
            # 核心指标
            'total_records': total,
            'avg_price': _calculate_avg(data, '价格(万元)'),
            'avg_area': _calculate_avg(data, '面积(㎡)'),
            'avg_year': round(_calculate_avg(data, '年份'), 0),

            # 各市区分布（按数量降序）
            'district_distribution': [
                {'name': name, 'count': count}
                for name, count in district_counter.most_common()
            ],

            # 电梯分布
            'elevator_distribution': [
                {'name': '有电梯', 'count': elevator_counter.get('有电梯', 0)},
                {'name': '无电梯', 'count': elevator_counter.get('无电梯', 0)}
            ],

            # 装修情况分布
            'decoration_distribution': [
                {'name': name, 'count': count}
                for name, count in decoration_counter.most_common()
            ]
        }
    })


# ==================== 市区分布接口 ====================
@stats_bp.route('/district', methods=['GET'])
def get_district_stats():
    """
        获取各市区的详细统计（房源数、均价、均面积）
        URL: /api/stats/district
    """
    data = _get_data()

    # 按市区分组统计
    district_data = defaultdict(list)
    for item in data:
        district = item.get('市区')
        if district:
            district_data[district].append(item)

    result = []
    for district, items in district_data.items():
        result.append({
            'name': district,
            'count': len(items),
            'avg_price': _calculate_avg(items, '价格(万元)'),
            'avg_area': _calculate_avg(items, '面积(㎡)'),
            'avg_year': round(_calculate_avg(items, '年份'), 0)
        })

    # 按房源数量降序排列
    result.sort(key=lambda x: x['count'], reverse=True)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': result
    })


# ==================== 电梯分布接口 ====================
@stats_bp.route('/elevator', methods=['GET'])
def get_elevator_stats():
    """
        获取电梯分布统计（有电梯 vs 无电梯的房源数、均价、均面积）
        URL: /api/stats/elevator
    """
    data = _get_data()

    # 按电梯分组
    elevator_data = defaultdict(list)
    for item in data:
        elevator = item.get('电梯')
        if elevator:
            elevator_data[elevator].append(item)

    # 跨维度交叉：各市区 × 电梯
    district_cross = defaultdict(lambda: {'有电梯': 0, '无电梯': 0})
    for item in data:
        district = item.get('市区')
        elevator = item.get('电梯')
        if district and elevator:
            district_cross[district][elevator] += 1

    cross_result = []
    for district, elevator_counts in district_cross.items():
        cross_result.append({
            'name': district,
            '有电梯': elevator_counts['有电梯'],
            '无电梯': elevator_counts['无电梯']
        })
    # 按总量降序
    cross_result.sort(key=lambda x: x['有电梯'] + x['无电梯'], reverse=True)

    result = []
    for elevator, items in elevator_data.items():
        result.append({
            'name': elevator,
            'count': len(items),
            'avg_price': _calculate_avg(items, '价格(万元)'),
            'avg_area': _calculate_avg(items, '面积(㎡)')
        })

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': {
            'distribution': result,
            'district_cross': cross_result  # 各市区有电梯/无电梯交叉统计
        }
    })


# ==================== 价格区间分布接口 ====================
@stats_bp.route('/price_range', methods=['GET'])
def get_price_range():
    """
        获取价格区间分布统计
        URL: /api/stats/price_range
    """
    data = _get_data()
    distribution = _calculate_range_distribution(data, '价格(万元)', PRICE_RANGES)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': {
            'avg_price': _calculate_avg(data, '价格(万元)'),
            'distribution': distribution
        }
    })


# ==================== 面积区间分布接口 ====================
@stats_bp.route('/area_range', methods=['GET'])
def get_area_range():
    """
        获取面积区间分布统计
        URL: /api/stats/area_range
    """
    data = _get_data()
    distribution = _calculate_range_distribution(data, '面积(㎡)', AREA_RANGES)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': {
            'avg_area': _calculate_avg(data, '面积(㎡)'),
            'distribution': distribution
        }
    })


# ==================== 装修情况分布接口 ====================
@stats_bp.route('/decoration', methods=['GET'])
def get_decoration_stats():
    """
        获取装修情况分布统计
        URL: /api/stats/decoration
    """
    data = _get_data()

    # 按装修情况分组
    deco_data = defaultdict(list)
    for item in data:
        decoration = item.get('装修情况')
        if decoration:
            deco_data[decoration].append(item)

    result = []
    for decoration, items in deco_data.items():
        result.append({
            'name': decoration,
            'count': len(items),
            'avg_price': _calculate_avg(items, '价格(万元)'),
            'avg_area': _calculate_avg(items, '面积(㎡)')
        })

    # 按数量降序
    result.sort(key=lambda x: x['count'], reverse=True)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': result
    })


# ==================== 年份分布接口 ====================
@stats_bp.route('/year', methods=['GET'])
def get_year_stats():
    """
        获取建房年份分布统计
        URL: /api/stats/year
    """
    data = _get_data()
    distribution = _calculate_range_distribution(data, '年份', YEAR_RANGES)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': {
            'avg_year': round(_calculate_avg(data, '年份'), 0),
            'distribution': distribution
        }
    })


# ==================== 户型分布接口 ====================
@stats_bp.route('/room_type', methods=['GET'])
def get_room_type_stats():
    """
        获取户型分布统计
        URL: /api/stats/room_type
    """
    data = _get_data()

    # 统计数据集中有效的户型
    valid_data = [item for item in data if item.get('户型')]

    distribution = _distribution_counter(valid_data, '户型', top_n=30)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': distribution
    })


# ==================== 朝向分布接口 ====================
@stats_bp.route('/orientation', methods=['GET'])
def get_orientation_stats():
    """
        获取房屋朝向分布统计
        URL: /api/stats/orientation
    """
    data = _get_data()

    valid_data = [item for item in data if item.get('朝向')]

    distribution = _distribution_counter(valid_data, '朝向', top_n=20)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': distribution
    })


# ==================== 楼层分布接口 ====================
@stats_bp.route('/floor', methods=['GET'])
def get_floor_stats():
    """
        获取楼层区间分布统计
        URL: /api/stats/floor
    """
    data = _get_data()
    distribution = _calculate_range_distribution(data, '楼层', FLOOR_RANGES)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': {
            'avg_floor': round(_calculate_avg(data, '楼层'), 1),
            'distribution': distribution
        }
    })
