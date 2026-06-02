# -*- coding: utf-8 -*-
"""
    Flask 后端应用入口
    数据可视化项目 - 二手房数据后端服务
"""
from flask import Flask
from flask_cors import CORS
from routes import register_routes
from data_loader import data_loader
from database import init_database, seed_chart_configs
from config import HOST, PORT, DEBUG, CORS_ORIGINS, CORS_HEADERS, CORS_METHODS


def create_app():
    """
        创建并配置 Flask 应用实例
        返回：
            Flask: 配置完成的 Flask 应用
    """
    app = Flask(__name__)

    # 配置 session 加密密钥（用于登录状态保持）
    app.config['SECRET_KEY'] = 'er_shou_fang_data_visualization_2024_secret_key'

    # 配置 JSON 输出支持中文（不转义 Unicode）
    app.config['JSON_AS_ASCII'] = False
    # 配置 JSON 自动排序键
    app.config['JSON_SORT_KEYS'] = False

    # 配置 CORS 跨域支持
    # supports_credentials=True 允许前端携带 cookie/session 信息
    CORS(app, origins=CORS_ORIGINS, allow_headers=CORS_HEADERS,
         methods=CORS_METHODS, supports_credentials=True)

    # 注册所有蓝图路由
    register_routes(app)

    # 应用启动时初始化数据库并预加载数据（确保第一个请求不需要等待）
    with app.app_context():
        # 先初始化数据库（建表 + CSV 数据导入）
        print('[启动] 初始化数据库...')
        init_database()
        # 再从数据库预加载数据到内存
        print('[启动] 预加载数据集到内存...')
        count = len(data_loader.get_data())
        print(f'[启动] 数据集加载完成，共 {count} 条记录')
        # 预置可视化大屏图表配置
        print('[启动] 预置图表配置...')
        seed_chart_configs()

    # 根路径健康检查接口
    @app.route('/')
    def health_check():
        return {
            'code': 200,
            'message': 'success',
            'data': {
                'status': 'running',
                'service': '二手房数据可视化后端',
                'total_records': count,
                'apis': {
                    'auth': [
                        '/api/auth/login (POST)',
                        '/api/auth/logout (POST)',
                        '/api/auth/status (GET)'
                    ],
                    'stats': [
                        '/api/stats/summary',
                        '/api/stats/district',
                        '/api/stats/elevator',
                        '/api/stats/price_range',
                        '/api/stats/area_range',
                        '/api/stats/decoration',
                        '/api/stats/year',
                        '/api/stats/room_type',
                        '/api/stats/orientation',
                        '/api/stats/floor'
                    ],
                    'data': [
                        '/api/data/list',
                        '/api/data/filters'
                    ],
                    'admin': [
                        '/api/admin/login (POST)',
                        '/api/admin/logout (POST)',
                        '/api/admin/status (GET)',
                        '/api/admin/charts (GET/POST)',
                        '/api/admin/charts/<id> (PUT/DELETE)',
                        '/api/admin/charts/generate (POST)',
                        '/api/admin/charts/fields (GET)',
                        '/api/admin/charts/search (GET)'
                    ]
                }
            }
        }

    # 404 处理
    @app.errorhandler(404)
    def not_found(error):
        return {'code': 404, 'message': '接口不存在', 'data': None}, 404

    # 500 处理
    @app.errorhandler(500)
    def internal_error(error):
        return {'code': 500, 'message': '服务器内部错误', 'data': None}, 500

    return app


# 创建应用实例
app = create_app()

# ============ 启动入口 ============
if __name__ == '__main__':
    print('=' * 55)
    print('  二手房数据可视化后端服务启动中...')
    print(f'  服务地址: http://{HOST}:{PORT}')
    print(f'  健康检查: http://localhost:{PORT}/')
    print(f'  API 文档: http://localhost:{PORT}/')
    print('=' * 55)
    app.run(host=HOST, port=PORT, debug=DEBUG)
