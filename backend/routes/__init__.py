# -*- coding: utf-8 -*-
"""
    路由蓝图注册模块
    将统计接口、数据接口、认证接口、导出接口和对话接口的蓝图统一注册到 Flask 应用
"""
from flask import Blueprint

# 创建统计接口蓝图，URL前缀为 /api/stats
stats_bp = Blueprint('stats', __name__, url_prefix='/api/stats')

# 创建数据接口蓝图，URL前缀为 /api/data
data_bp = Blueprint('data', __name__, url_prefix='/api/data')

# 创建认证接口蓝图，URL前缀为 /api/auth
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

# 创建导出接口蓝图，URL前缀为 /api/export
export_bp = Blueprint('export', __name__, url_prefix='/api/export')

# 创建对话记录接口蓝图，URL前缀为 /api/conv
conv_bp = Blueprint('conv', __name__, url_prefix='/api/conv')

# 创建后台管理接口蓝图，URL前缀为 /api/admin
admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

# 导入路由处理函数（必须在蓝图创建之后导入，避免循环引用）
from routes import stats as stats_routes          # noqa: F401, E402
from routes import data as data_routes            # noqa: F401, E402
from routes import auth as auth_routes            # noqa: F401, E402
from routes import export_routes                  # noqa: F401, E402
from routes import conversation as conv_routes    # noqa: F401, E402
from routes import admin as admin_routes          # noqa: F401, E402


def register_routes(app):
    """
        将所有蓝图注册到 Flask 应用实例
        参数：
            app: Flask 应用实例
    """
    app.register_blueprint(stats_bp)
    app.register_blueprint(data_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(export_bp)
    app.register_blueprint(conv_bp)
    app.register_blueprint(admin_bp)
