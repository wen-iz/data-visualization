# -*- coding: utf-8 -*-
"""
    图表导出路由模块
    负责接收前端传来的 base64 编码的图表图片数据，保存为 PNG 文件到项目根目录下的 images 文件夹
"""
import base64
import os
import re
from datetime import datetime
from flask import request, jsonify
from routes import export_bp


@export_bp.route('/chart', methods=['POST'])
def export_chart():
    """
        接收单个图表图片并保存为 PNG 文件
        请求体 JSON 格式：
        {
            "imageData": "data:image/png;base64,iVBORw0KGgo...",
            "fileName": "各市区房源分布"  // 可选，不传则自动生成
        }
        返回：
        {
            "code": 200,
            "message": "图片保存成功",
            "data": { "fileName": "各市区房源分布.png", "filePath": "images/各市区房源分布.png" }
        }
    """
    try:
        # 获取请求数据
        data = request.get_json()
        if not data:
            return jsonify({'code': 400, 'message': '请求数据为空', 'data': None}), 400

        image_data = data.get('imageData', '')
        file_name = data.get('fileName', '')

        if not image_data:
            return jsonify({'code': 400, 'message': '图片数据为空', 'data': None}), 400

        # 移除 base64 数据中的前缀（data:image/png;base64,）
        if 'base64,' in image_data:
            image_data = image_data.split('base64,')[1]

        # 解码 base64 数据
        try:
            image_bytes = base64.b64decode(image_data)
        except Exception:
            return jsonify({'code': 400, 'message': 'base64 解码失败', 'data': None}), 400

        # 生成文件名（如果未提供则自动生成带时间戳的文件名）
        if not file_name:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            file_name = f'chart_{timestamp}'

        # 清理文件名中的非法字符（Windows 不允许的字符）
        safe_name = re.sub(r'[\\/:*?"<>|]', '_', file_name)
        safe_name = f'{safe_name}.png'

        # 确定保存路径：项目根目录下的 images 文件夹
        # 当前文件在 backend/routes/ 下，需要回到项目根目录
        current_dir = os.path.dirname(os.path.abspath(__file__))  # backend/routes/
        backend_dir = os.path.dirname(current_dir)                 # backend/
        project_root = os.path.dirname(backend_dir)                # 项目根目录/

        images_dir = os.path.join(project_root, 'images')

        # 确保 images 文件夹存在
        if not os.path.exists(images_dir):
            os.makedirs(images_dir)

        # 保存文件
        file_path = os.path.join(images_dir, safe_name)
        with open(file_path, 'wb') as f:
            f.write(image_bytes)

        return jsonify({
            'code': 200,
            'message': '图片保存成功',
            'data': {
                'fileName': safe_name,
                'filePath': f'images/{safe_name}'
            }
        })

    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'服务器内部错误: {str(e)}',
            'data': None
        }), 500


@export_bp.route('/charts', methods=['POST'])
def export_charts():
    """
        批量接收多个图表图片并保存为 PNG 文件
        请求体 JSON 格式：
        {
            "charts": [
                { "imageData": "data:image/png;base64,...", "fileName": "各市区房源分布" },
                { "imageData": "data:image/png;base64,...", "fileName": "电梯配置情况" },
                ...
            ]
        }
        返回：
        {
            "code": 200,
            "message": "所有图表导出成功",
            "data": { "savedFiles": [...], "totalCount": 10 }
        }
    """
    try:
        # 获取请求数据
        data = request.get_json()
        if not data:
            return jsonify({'code': 400, 'message': '请求数据为空', 'data': None}), 400

        charts = data.get('charts', [])
        if not charts or not isinstance(charts, list):
            return jsonify({'code': 400, 'message': '图表数据格式错误', 'data': None}), 400

        # 确定保存路径
        current_dir = os.path.dirname(os.path.abspath(__file__))
        backend_dir = os.path.dirname(current_dir)
        project_root = os.path.dirname(backend_dir)
        images_dir = os.path.join(project_root, 'images')

        # 确保 images 文件夹存在
        if not os.path.exists(images_dir):
            os.makedirs(images_dir)

        saved_files = []
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        for idx, chart in enumerate(charts):
            image_data = chart.get('imageData', '')
            file_name = chart.get('fileName', '')

            if not image_data:
                continue

            # 移除 base64 前缀
            if 'base64,' in image_data:
                image_data = image_data.split('base64,')[1]

            try:
                image_bytes = base64.b64decode(image_data)
            except Exception:
                continue

            # 生成文件名
            if not file_name:
                file_name = f'chart_{timestamp}_{idx + 1}'

            safe_name = re.sub(r'[\\/:*?"<>|]', '_', file_name)
            safe_name = f'{safe_name}_{timestamp}.png'

            file_path = os.path.join(images_dir, safe_name)
            with open(file_path, 'wb') as f:
                f.write(image_bytes)

            saved_files.append(safe_name)

        return jsonify({
            'code': 200,
            'message': f'成功导出 {len(saved_files)} 个图表',
            'data': {
                'savedFiles': saved_files,
                'totalCount': len(saved_files)
            }
        })

    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'服务器内部错误: {str(e)}',
            'data': None
        }), 500
