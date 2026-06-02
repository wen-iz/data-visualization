-- ============================================================
-- 二手房数据可视化平台 - 数据库建表语句
-- 数据库类型：SQLite3
-- 编码格式：UTF-8
-- 创建日期：2026-05-15
-- ============================================================

-- ------------------------------------------------------------
-- 1. 用户表 (users)
--    存储系统登录用户信息，支持多用户体系
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,  -- 用户唯一ID，自增主键
    username    VARCHAR(50)  NOT NULL UNIQUE,        -- 用户名，不可重复
    password    VARCHAR(255) NOT NULL,               -- 密码（明文存储，生产环境应使用哈希）
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP   -- 用户创建时间
);

-- ------------------------------------------------------------
-- 2. 二手房数据表 (house_data)
--    存储CSV导入的二手房房源数据，23,677 条记录
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS house_data (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,  -- 数据唯一ID，自增主键
    district    VARCHAR(50),                         -- 市区，如朝阳、海淀等
    community   VARCHAR(100),                        -- 小区名称
    room_type   VARCHAR(50),                         -- 户型，如2室1厅、3室2厅等
    orientation VARCHAR(50),                         -- 朝向，如南北、南、东西等
    floor       REAL,                                -- 所在楼层数
    decoration  VARCHAR(50),                         -- 装修情况，如精装、简装、毛坯等
    elevator    VARCHAR(20),                         -- 是否有电梯：有电梯 / 无电梯
    area        REAL,                                -- 房屋面积，单位：平方米
    price       REAL,                                -- 房屋总价，单位：万元
    year        INTEGER                              -- 房屋建成年份
);

-- 为常用查询字段创建索引，提升查询性能
CREATE INDEX IF NOT EXISTS idx_house_district    ON house_data(district);
CREATE INDEX IF NOT EXISTS idx_house_room_type   ON house_data(room_type);
CREATE INDEX IF NOT EXISTS idx_house_orientation ON house_data(orientation);
CREATE INDEX IF NOT EXISTS idx_house_decoration  ON house_data(decoration);
CREATE INDEX IF NOT EXISTS idx_house_elevator    ON house_data(elevator);
CREATE INDEX IF NOT EXISTS idx_house_price       ON house_data(price);
CREATE INDEX IF NOT EXISTS idx_house_area        ON house_data(area);
CREATE INDEX IF NOT EXISTS idx_house_year        ON house_data(year);
CREATE INDEX IF NOT EXISTS idx_house_floor       ON house_data(floor);

-- ------------------------------------------------------------
-- 3. AI 对话记录表 (ai_conversations)
--    存储用户与AI助手的对话历史，按用户ID和会话ID隔离
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai_conversations (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,  -- 记录唯一ID
    user_id         INTEGER NOT NULL,                    -- 用户ID，关联 users 表
    conversation_id VARCHAR(64)  NOT NULL,               -- 会话ID，同一轮对话共享（UUID格式）
    role            VARCHAR(20)  NOT NULL,               -- 消息角色：user / assistant / system
    content         TEXT,                                -- 消息文本内容
    chart_config    TEXT,                                -- ECharts 图表配置 JSON（仅 AI 回复可能包含）
    token_usage     TEXT,                                -- Token 使用量 JSON（仅 AI 回复包含）
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,  -- 消息创建时间
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 为会话查询创建索引
CREATE INDEX IF NOT EXISTS idx_conv_user_id         ON ai_conversations(user_id);
CREATE INDEX IF NOT EXISTS idx_conv_conversation_id ON ai_conversations(conversation_id);
CREATE INDEX IF NOT EXISTS idx_conv_created_at      ON ai_conversations(created_at);

-- ------------------------------------------------------------
-- 4. 图表配置表 (chart_configs)
--    存储可视化大屏的图表配置，方便后台管理
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS chart_configs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       VARCHAR(200) NOT NULL,
    chart_type  VARCHAR(50)  NOT NULL,
    x_field     VARCHAR(100),
    y_field     VARCHAR(100),
    config      TEXT,
    description TEXT,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_chart_title ON chart_configs(title);

-- ------------------------------------------------------------
-- 5. 管理员表 (admins)
--    独立于普通用户表，用于后台管理登录
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS admins (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    username    VARCHAR(50)  NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- 6. 插入默认管理员用户（普通用户 + 后台管理员）
--    普通用户：admin / 123456
--    后台管理员：admin / 123456
-- ------------------------------------------------------------
INSERT INTO users (username, password) VALUES ('admin', '123456');
INSERT INTO admins (username, password) VALUES ('admin', '123456');
