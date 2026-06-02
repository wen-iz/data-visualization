# -*- coding: utf-8 -*-
"""
    数据库连接与管理模块
    使用 SQLite3 作为本地数据库，提供连接池、初始化、数据导入等功能
    替换原来基于 CSV 文件的数据存储方式，实现数据持久化
"""
import sqlite3
import os
import csv
import json
import threading

# ============ 数据库配置 ============

# 数据库文件路径（位于 backend 目录下）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'data.db')

# SQL 建表脚本文件路径
SQL_FILE_PATH = os.path.join(BASE_DIR, 'database.sql')

# CSV 数据文件路径（位于项目根目录）
CSV_FILE_PATH = os.path.join(os.path.dirname(BASE_DIR), '二手房数据.csv')
CSV_ENCODING = 'gbk'

# 使用线程本地存储确保每个线程有独立的数据库连接
_local = threading.local()


def get_connection():
    """
        获取当前线程的数据库连接
        如果当前线程还没有连接，则创建新连接
        返回：
            sqlite3.Connection: 数据库连接对象
    """
    if not hasattr(_local, 'connection') or _local.connection is None:
        _local.connection = sqlite3.connect(DB_PATH)
        # 启用 WAL 模式提升并发性能
        _local.connection.execute('PRAGMA journal_mode=WAL')
        # 启用外键约束
        _local.connection.execute('PRAGMA foreign_keys=ON')
        # 返回字典格式的行数据
        _local.connection.row_factory = sqlite3.Row
    return _local.connection


def close_connection():
    """
        关闭当前线程的数据库连接
    """
    if hasattr(_local, 'connection') and _local.connection is not None:
        _local.connection.close()
        _local.connection = None


def init_database():
    """
        初始化数据库：创建表结构并导入 CSV 数据
        如果 house_data 表已存在且有数据，则只执行建表脚本（添加新表），跳过 CSV 导入
        返回：
            bool: 是否为新创建的数据库
    """
    conn = get_connection()
    cursor = conn.cursor()

    # 检查是否已初始化（house_data 表是否存在且有数据）
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='house_data'"
    )
    table_exists = cursor.fetchone() is not None

    data_already_loaded = False
    if table_exists:
        cursor.execute("SELECT COUNT(*) as cnt FROM house_data")
        row = cursor.fetchone()
        if row and row['cnt'] > 0:
            data_already_loaded = True

    if data_already_loaded:
        print('[数据库] house_data 已有数据，只执行建表脚本以创建可能新增的表...')
    else:
        print('[数据库] 开始初始化数据库...')

    # 使用 executescript() 一次性执行完整的 SQL 建表脚本
    # 所有表都使用 IF NOT EXISTS，所以重复执行不会出错
    with open(SQL_FILE_PATH, 'r', encoding='utf-8') as f:
        sql_script = f.read()

    # 将 INSERT 语句替换为 INSERT OR IGNORE，避免重复插入报错
    sql_script = sql_script.replace(
        'INSERT INTO users (username, password) VALUES',
        'INSERT OR IGNORE INTO users (username, password) VALUES'
    )
    sql_script = sql_script.replace(
        'INSERT INTO admins (username, password) VALUES',
        'INSERT OR IGNORE INTO admins (username, password) VALUES'
    )

    try:
        cursor.executescript(sql_script)
        conn.commit()
        print('[数据库] SQL建表脚本执行成功')
    except sqlite3.Error as e:
        print(f'[数据库] SQL建表脚本执行失败: {e}')
        conn.rollback()
        return False

    # 导入 CSV 数据到 house_data 表（仅在首次初始化时执行）
    if not data_already_loaded:
        _import_csv_to_db(conn)

    conn.commit()
    print('[数据库] 数据库初始化完成')
    return not data_already_loaded


def _import_csv_to_db(conn):
    """
        将 CSV 文件数据导入到数据库的 house_data 表
        如果表已有数据则跳过导入
        参数：
            conn: 数据库连接对象
    """
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as cnt FROM house_data")
    row = cursor.fetchone()

    if row and row['cnt'] > 0:
        print(f'[数据库] house_data 表已有 {row["cnt"]} 条数据，跳过CSV导入')
        return

    if not os.path.exists(CSV_FILE_PATH):
        print(f'[数据库] CSV文件未找到: {CSV_FILE_PATH}，跳过数据导入')
        return

    print(f'[数据库] 正在从CSV文件导入数据: {CSV_FILE_PATH}')

    insert_sql = """
        INSERT INTO house_data (district, community, room_type, orientation, floor, decoration, elevator, area, price, year)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    import_count = 0
    import_error_count = 0
    batch_data = []

    with open(CSV_FILE_PATH, 'r', encoding=CSV_ENCODING, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                district = row.get('市区', '').strip()
                community = row.get('小区', '').strip()

                # 过滤市区或小区为空的行
                if not district or not community:
                    continue

                room_type = row.get('户型', '').strip()
                orientation = row.get('朝向', '').strip()

                # 楼层数值转换
                floor_str = row.get('楼层', '').strip()
                try:
                    floor = float(floor_str)
                except (ValueError, TypeError):
                    floor = None

                decoration = row.get('装修情况', '').strip()
                elevator = row.get('电梯', '').strip()

                # 面积数值转换
                area_str = row.get('面积(㎡)', '').strip()
                try:
                    area = float(area_str)
                except (ValueError, TypeError):
                    area = None

                # 价格数值转换
                price_str = row.get('价格(万元)', '').strip()
                try:
                    price = float(price_str)
                except (ValueError, TypeError):
                    price = None

                # 年份数值转换
                year_str = row.get('年份', '').strip()
                try:
                    year = float(year_str)
                except (ValueError, TypeError):
                    year = None

                batch_data.append((
                    district, community, room_type, orientation,
                    floor, decoration, elevator, area, price, year
                ))
                import_count += 1

                # 每 5000 条批量插入一次，避免内存占用过大
                if len(batch_data) >= 5000:
                    cursor.executemany(insert_sql, batch_data)
                    conn.commit()
                    print(f'[数据库] 已导入 {import_count} 条数据...')
                    batch_data = []

            except Exception as e:
                import_error_count += 1
                if import_error_count <= 5:
                    print(f'[数据库] 数据导入错误: {e}')

    # 插入剩余数据
    if batch_data:
        cursor.executemany(insert_sql, batch_data)
        conn.commit()

    print(f'[数据库] CSV导入完成，共导入 {import_count} 条数据，跳过 {import_error_count} 条异常记录')


# ============ 数据查询辅助函数 ============

def fetch_all(sql, params=None):
    """
        执行查询并返回所有结果的字典列表
        参数：
            sql: SQL 查询语句
            params: 查询参数元组
        返回：
            list[dict]: 查询结果列表
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, params or ())
    rows = cursor.fetchall()
    return [dict(row) for row in rows]


def fetch_one(sql, params=None):
    """
        执行查询并返回第一条结果的字典
        参数：
            sql: SQL 查询语句
            params: 查询参数元组
        返回：
            dict or None: 查询结果
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, params or ())
    row = cursor.fetchone()
    return dict(row) if row else None


def execute(sql, params=None):
    """
        执行非查询语句（INSERT/UPDATE/DELETE）
        参数：
            sql: SQL 语句
            params: 参数元组
        返回：
            int: 受影响的行数
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, params or ())
    conn.commit()
    return cursor.rowcount


def execute_many(sql, params_list):
    """
        批量执行非查询语句
        参数：
            sql: SQL 语句
            params_list: 参数元组列表
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executemany(sql, params_list)
    conn.commit()


# ============ 用户认证辅助函数 ============

def get_user_by_username(username):
    """
        根据用户名查询用户信息
        参数：
            username (str): 用户名
        返回：
            dict or None: 用户信息字典，包含 id、username、password 等字段
    """
    return fetch_one(
        "SELECT id, username, password, created_at FROM users WHERE username = ?",
        (username,)
    )


def get_user_by_id(user_id):
    """
        根据用户ID查询用户信息
        参数：
            user_id (int): 用户ID
        返回：
            dict or None: 用户信息字典
    """
    return fetch_one(
        "SELECT id, username, password, created_at FROM users WHERE id = ?",
        (user_id,)
    )


# ============ AI 对话记录辅助函数 ============

def save_conversation_message(user_id, conversation_id, role, content, chart_config=None, token_usage=None):
    """
        保存一条 AI 对话消息到数据库
        参数：
            user_id (int): 用户ID
            conversation_id (str): 会话ID
            role (str): 角色（user/assistant/system）
            content (str): 消息内容
            chart_config (dict|None): 图表配置
            token_usage (dict|None): Token使用量
    """
    return execute(
        """INSERT INTO ai_conversations (user_id, conversation_id, role, content, chart_config, token_usage)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            user_id,
            conversation_id,
            role,
            content,
            json.dumps(chart_config, ensure_ascii=False) if chart_config else None,
            json.dumps(token_usage, ensure_ascii=False) if token_usage else None
        )
    )


def get_user_conversations(user_id):
    """
        获取用户的所有会话列表（按时间和会话分组）
        返回每个会话的最新一条用户消息作为预览
        参数：
            user_id (int): 用户ID
        返回：
            list[dict]: 会话列表
    """
    return fetch_all(
        """SELECT
               conversation_id,
               MIN(created_at) as created_at,
               (SELECT content FROM ai_conversations
                WHERE conversation_id = ac.conversation_id AND role = 'user'
                ORDER BY created_at ASC LIMIT 1) as title
           FROM ai_conversations ac
           WHERE user_id = ?
           GROUP BY conversation_id
           ORDER BY created_at DESC""",
        (user_id,)
    )


def get_conversation_messages(user_id, conversation_id):
    """
        获取指定会话的所有消息
        参数：
            user_id (int): 用户ID
            conversation_id (str): 会话ID
        返回：
            list[dict]: 消息列表
    """
    rows = fetch_all(
        """SELECT id, role, content, chart_config, token_usage, created_at
           FROM ai_conversations
           WHERE user_id = ? AND conversation_id = ?
           ORDER BY created_at ASC""",
        (user_id, conversation_id)
    )

    # 解析 JSON 字段
    for row in rows:
        if row.get('chart_config'):
            try:
                row['chart_config'] = json.loads(row['chart_config'])
            except (json.JSONDecodeError, TypeError):
                row['chart_config'] = None
        if row.get('token_usage'):
            try:
                row['token_usage'] = json.loads(row['token_usage'])
            except (json.JSONDecodeError, TypeError):
                row['token_usage'] = None

    return rows


def delete_conversation(user_id, conversation_id):
    """
        删除指定会话的所有消息
        参数：
            user_id (int): 用户ID
            conversation_id (str): 会话ID
        返回：
            int: 删除的行数
    """
    return execute(
        "DELETE FROM ai_conversations WHERE user_id = ? AND conversation_id = ?",
        (user_id, conversation_id)
    )


# ============ 管理员认证辅助函数 ============

def get_admin_by_username(username):
    """
        根据用户名查询管理员信息
        参数：
            username (str): 用户名
        返回：
            dict or None: 管理员信息字典
    """
    return fetch_one(
        "SELECT id, username, password, created_at FROM admins WHERE username = ?",
        (username,)
    )


# ============ 图表配置 CRUD 辅助函数 ============

def create_chart_config(title, chart_type, x_field, y_field, config=None, description=None):
    """
        新增一个图表配置
        参数：
            title (str): 图表标题
            chart_type (str): 图表类型（bar, pie, line等）
            x_field (str): X轴字段名
            y_field (str): Y轴字段名
            config (dict|None): ECharts 配置 JSON
            description (str|None): 图表描述
        返回：
            int: 新创建的图表ID
    """
    cursor = get_connection().cursor()
    cursor.execute(
        """INSERT INTO chart_configs (title, chart_type, x_field, y_field, config, description)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            title,
            chart_type,
            x_field,
            y_field,
            json.dumps(config, ensure_ascii=False) if config else None,
            description
        )
    )
    get_connection().commit()
    return cursor.lastrowid


def get_all_chart_configs():
    """
        获取所有图表配置列表
        返回：
            list[dict]: 图表配置列表
    """
    rows = fetch_all(
        "SELECT id, title, chart_type, x_field, y_field, config, description, created_at, updated_at FROM chart_configs ORDER BY id DESC"
    )
    for row in rows:
        if row.get('config'):
            try:
                row['config'] = json.loads(row['config'])
            except (json.JSONDecodeError, TypeError):
                row['config'] = None
    return rows


def get_chart_config_by_id(chart_id):
    """
        根据ID获取单个图表配置
        参数：
            chart_id (int): 图表ID
        返回：
            dict or None: 图表配置
    """
    row = fetch_one(
        "SELECT id, title, chart_type, x_field, y_field, config, description, created_at, updated_at FROM chart_configs WHERE id = ?",
        (chart_id,)
    )
    if row and row.get('config'):
        try:
            row['config'] = json.loads(row['config'])
        except (json.JSONDecodeError, TypeError):
            row['config'] = None
    return row


def update_chart_config(chart_id, title=None, chart_type=None, x_field=None, y_field=None, config=None, description=None):
    """
        根据ID修改图表配置
        参数：
            chart_id (int): 图表ID
            title (str|None): 图表标题
            chart_type (str|None): 图表类型
            x_field (str|None): X轴字段名
            y_field (str|None): Y轴字段名
            config (dict|None): ECharts 配置 JSON
            description (str|None): 图表描述
        返回：
            int: 受影响的行数
    """
    fields = []
    values = []

    if title is not None:
        fields.append("title = ?")
        values.append(title)
    if chart_type is not None:
        fields.append("chart_type = ?")
        values.append(chart_type)
    if x_field is not None:
        fields.append("x_field = ?")
        values.append(x_field)
    if y_field is not None:
        fields.append("y_field = ?")
        values.append(y_field)
    if config is not None:
        fields.append("config = ?")
        values.append(json.dumps(config, ensure_ascii=False))
    if description is not None:
        fields.append("description = ?")
        values.append(description)

    if not fields:
        return 0

    fields.append("updated_at = CURRENT_TIMESTAMP")
    values.append(chart_id)

    sql = f"UPDATE chart_configs SET {', '.join(fields)} WHERE id = ?"
    return execute(sql, tuple(values))


def delete_chart_config(chart_id):
    """
        根据ID删除图表配置
        参数：
            chart_id (int): 图表ID
        返回：
            int: 删除的行数
    """
    return execute("DELETE FROM chart_configs WHERE id = ?", (chart_id,))


def seed_chart_configs():
    """
        预置可视化大屏的所有图表配置到 chart_configs 表
        仅在表为空时执行，避免重复插入
    """
    existing = get_all_chart_configs()
    if existing:
        print('[数据库] chart_configs 已有数据，跳过预置')
        return

    charts = [
        ('各市区房源分布', 'bar', 'district', 'count', '按市区统计房源数量，展示各区域房源分布情况'),
        ('电梯配置情况', 'pie', 'elevator', 'count', '有电梯与无电梯的房源占比统计'),
        ('价格区间分布（万元）', 'bar', 'price', 'count', '按价格区间统计房源数量'),
        ('面积区间分布（㎡）', 'bar', 'area', 'count', '按面积区间统计房源数量'),
        ('市区热度词云', 'wordcloud', 'district', 'count', '主要市区的房源热度词云图'),
        ('户型分布 Top 10', 'bar', 'room_type', 'count', '热门户型分布情况，展示Top 10'),
        ('装修情况', 'rose', 'decoration', 'count', '不同装修类型的房源分布统计'),
        ('房屋朝向', 'rose', 'orientation', 'count', '房屋朝向分布情况统计'),
        ('建成年份分布', 'bar', 'year', 'count', '按建成年份统计房源数量'),
        ('楼层区间分布', 'bar', 'floor', 'count', '按楼层区间统计房源数量'),
    ]

    for title, chart_type, x_field, y_field, desc in charts:
        create_chart_config(title, chart_type, x_field, y_field, description=desc)

    print(f'[数据库] 已预置 {len(charts)} 个可视化大屏图表配置')
