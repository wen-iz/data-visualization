# 二手房数据可视化 - 后端 API 接口文档

> **服务地址**: `http://localhost:5000`  
> **数据总量**: 23,677 条北京市二手房房源记录  
> **接口数量**: 认证接口 3 个 + 统计接口 10 个 + 数据接口 2 个 + 健康检查 1 个 = 共 16 个  
> **请求方式**: 除特别标注外均使用 `GET` 方法  
> **响应格式**: JSON  

---

## 目录

- [1. 通用说明](#1-通用说明)
- [2. 健康检查](#2-健康检查)
- [3. 登录认证接口](#3-登录认证接口)
  - [3.1 用户登录](#31-用户登录)
  - [3.2 用户登出](#32-用户登出)
  - [3.3 登录状态查询](#33-登录状态查询)
- [4. 统计聚合接口](#4-统计聚合接口)
  - [4.1 数据总览](#41-数据总览)
  - [4.2 市区分布](#42-市区分布)
  - [4.3 电梯分布](#43-电梯分布)
  - [4.4 价格区间分布](#44-价格区间分布)
  - [4.5 面积区间分布](#45-面积区间分布)
  - [4.6 装修情况分布](#46-装修情况分布)
  - [4.7 年份分布](#47-年份分布)
  - [4.8 户型分布](#48-户型分布)
  - [4.9 朝向分布](#49-朝向分布)
  - [4.10 楼层分布](#410-楼层分布)
- [5. 数据查询接口](#5-数据查询接口)
  - [5.1 房源列表](#51-房源列表)
  - [5.2 筛选选项](#52-筛选选项)
- [6. 错误码说明](#6-错误码说明)

---

## 1. 通用说明

### 1.1 统一响应格式

所有接口返回的 JSON 结构均遵循以下格式：

```json
{
  "code": 200,
  "message": "success",
  "data": { ... }
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| `code` | int | 状态码，200 表示成功，4xx 表示客户端错误，5xx 表示服务端错误 |
| `message` | string | 状态描述文本 |
| `data` | object/array/null | 具体的响应数据，各接口不同；失败时可能为 `null` |

### 1.2 数据集字段说明

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `市区` | string | 所属行政区，如：朝阳、海淀、丰台等 |
| `小区` | string | 小区名称 |
| `户型` | string | 房型描述，如：2室1厅、3室2厅 |
| `朝向` | string | 房屋朝向，如：南北、南、东西 |
| `楼层` | float | 所在楼层数 |
| `装修情况` | string | 装修程度，如：精装、简装、毛坯 |
| `电梯` | string | 有无电梯，取值：`"有电梯"` 或 `"无电梯"` |
| `面积(㎡)` | float | 建筑面积，单位平方米 |
| `价格(万元)` | float | 房源总价，单位万元 |
| `年份` | float | 建成年份 |

---

## 2. 健康检查

### GET `/`

服务健康检查与 API 导航，启动后第一件事可以访问此接口确认服务正常。

**请求示例**:
```
GET http://localhost:5000/
```

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `data.status` | string | 服务运行状态，正常返回 `"running"` |
| `data.service` | string | 服务名称 |
| `data.total_records` | int | 数据集总条数 |
| `data.apis` | object | 所有可用接口的导航目录 |

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "status": "running",
    "service": "二手房数据可视化后端",
    "total_records": 23677,
    "apis": {
      "auth": [
        "/api/auth/login (POST)",
        "/api/auth/logout (POST)",
        "/api/auth/status (GET)"
      ],
      "stats": [
        "/api/stats/summary",
        "/api/stats/district",
        "/api/stats/elevator",
        "/api/stats/price_range",
        "/api/stats/area_range",
        "/api/stats/decoration",
        "/api/stats/year",
        "/api/stats/room_type",
        "/api/stats/orientation",
        "/api/stats/floor"
      ],
      "data": [
        "/api/data/list",
        "/api/data/filters"
      ]
    }
  }
}
```

---

## 3. 登录认证接口

> **设计说明**: 当前采用无数据库的硬编码方式，只存在一个合法用户。后续如需扩展多用户体系，只需替换认证逻辑即可，接口协议不变。

| 项目 | 说明 |
|------|------|
| 认证方式 | 无数据库硬编码 |
| 合法账号 | 用户名 `admin`，密码 `123456`（仅此一个） |
| Token 机制 | 登录成功后返回 SHA256 生成的简单令牌 |
| Session 支持 | 同时将登录状态写入 Flask Session（服务端） |

### 3.1 用户登录

验证用户名和密码，成功则返回身份令牌。

```
POST /api/auth/login
```

**请求方式**: `POST`

**请求头**:
```
Content-Type: application/json
```

**请求体 (JSON)**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `username` | string | 是 | 用户名，固定值 `"admin"` |
| `password` | string | 是 | 密码，固定值 `"123456"` |

**请求体示例**:
```json
{
  "username": "admin",
  "password": "123456"
}
```

**成功响应** (code=200):

| 字段 | 类型 | 说明 |
|------|------|------|
| `data.token` | string | 登录成功后返回的身份令牌 |
| `data.username` | string | 当前登录的用户名 |

```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "token": "969142a1eef8eda49669d5d8a5224c2c4f83fe945517241391cc046bcb496515",
    "username": "admin"
  }
}
```

**失败响应**:

| 场景 | HTTP状态码 | code | message |
|------|:--:|:--:|------|
| 用户名或密码错误 | 401 | 401 | 用户名或密码错误 |
| 用户名或密码为空 | 400 | 400 | 用户名和密码不能为空 |
| 请求体为空 | 400 | 400 | 请求体不能为空，请传入 JSON 格式数据 |
| 请求体非 JSON 格式 | 400 | 400 | 请求体格式错误，请使用 JSON 格式 |

```json
{
  "code": 401,
  "message": "用户名或密码错误",
  "data": null
}
```

---

### 3.2 用户登出

清除当前用户的登录状态（Session）。

```
POST /api/auth/logout
```

**请求方式**: `POST`

**请求体**: 无（可选，不传亦可）

**响应示例**:
```json
{
  "code": 200,
  "message": "登出成功",
  "data": null
}
```

---

### 3.3 登录状态查询

查询当前用户是否已登录。

```
GET /api/auth/status
```

**请求方式**: `GET`

**请求参数**: 无

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `data.logged_in` | bool | 是否已登录 |
| `data.username` | string/null | 当前登录用户名，未登录时为 `null` |

**响应示例**（已登录）:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "logged_in": true,
    "username": "admin"
  }
}
```

**响应示例**（未登录）:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "logged_in": false,
    "username": null
  }
}
```

---

## 4. 统计聚合接口

### 4.1 数据总览

获取数据集的核心指标概览。

```
GET /api/stats/summary
```

**请求参数**: 无

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `total_records` | int | 房源总条数 |
| `avg_price` | float | 平均价格（万元） |
| `avg_area` | float | 平均面积（㎡） |
| `avg_year` | float | 平均建成年份 |
| `district_distribution` | array | 各市区房源数量分布（按数量降序） |
| `district_distribution[].name` | string | 市区名称 |
| `district_distribution[].count` | int | 该市区房源数量 |
| `elevator_distribution` | array | 电梯分布（有电梯/无电梯） |
| `decoration_distribution` | array | 装修情况分布 |

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total_records": 23677,
    "avg_price": 731.25,
    "avg_area": 98.47,
    "avg_year": 2001.0,
    "district_distribution": [
      { "name": "海淀", "count": 2983 },
      { "name": "朝阳", "count": 2796 },
      { "name": "丰台", "count": 2340 }
    ],
    "elevator_distribution": [
      { "name": "有电梯", "count": 9339 },
      { "name": "无电梯", "count": 6073 }
    ],
    "decoration_distribution": [
      { "name": "精装", "count": 11352 },
      { "name": "简装", "count": 5321 }
    ]
  }
}
```

---

### 4.2 市区分布

获取各市区房源的详细统计指标。

```
GET /api/stats/district
```

**请求参数**: 无

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | string | 市区名称 |
| `count` | int | 该市区房源总数 |
| `avg_price` | float | 该市区平均价格（万元） |
| `avg_area` | float | 该市区平均面积（㎡） |
| `avg_year` | float | 该市区平均建成年份 |

> 结果按 `count` 降序排列。

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    { "name": "海淀", "count": 2983, "avg_price": 827.74, "avg_area": 95.48, "avg_year": 1998.0 },
    { "name": "朝阳", "count": 2796, "avg_price": 653.21, "avg_area": 88.76, "avg_year": 2000.0 },
    { "name": "丰台", "count": 2340, "avg_price": 512.30, "avg_area": 85.12, "avg_year": 1999.0 }
  ]
}
```

---

### 4.3 电梯分布

获取有电梯与无电梯房源的对比统计，以及各市区的电梯交叉分布。

```
GET /api/stats/elevator
```

**请求参数**: 无

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `distribution` | array | 电梯总体分布 |
| `distribution[].name` | string | 有电梯 / 无电梯 |
| `distribution[].count` | int | 对应数量 |
| `distribution[].avg_price` | float | 该类型平均价格 |
| `distribution[].avg_area` | float | 该类型平均面积 |
| `district_cross` | array | 各市区 × 电梯的交叉统计 |
| `district_cross[].name` | string | 市区名称 |
| `district_cross[].有电梯` | int | 该市区有电梯房源数 |
| `district_cross[].无电梯` | int | 该市区无电梯房源数 |

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "distribution": [
      { "name": "有电梯", "count": 9339, "avg_price": 852.30, "avg_area": 103.52 },
      { "name": "无电梯", "count": 6073, "avg_price": 548.21, "avg_area": 92.15 }
    ],
    "district_cross": [
      { "name": "海淀", "有电梯": 1890, "无电梯": 1093 },
      { "name": "朝阳", "有电梯": 1856, "无电梯": 940 }
    ]
  }
}
```

---

### 4.4 价格区间分布

获取房源总价在各价格区间的数量分布。

```
GET /api/stats/price_range
```

**请求参数**: 无

**价格区间分段规则**:

| 区间 | 标签 |
|------|------|
| 0 ≤ x < 100 | 0-100万 |
| 100 ≤ x < 200 | 100-200万 |
| 200 ≤ x < 300 | 200-300万 |
| 300 ≤ x < 500 | 300-500万 |
| 500 ≤ x < 800 | 500-800万 |
| 800 ≤ x < 1200 | 800-1200万 |
| 1200 ≤ x < 2000 | 1200-2000万 |
| x ≥ 2000 | 2000万以上 |

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `avg_price` | float | 全量平均价格 |
| `distribution` | array | 区间分布列表 |
| `distribution[].label` | string | 区间标签 |
| `distribution[].min` | float | 区间下限 |
| `distribution[].max` | float/null | 区间上限（最后一档为 null） |
| `distribution[].count` | int | 该区间房源数量 |

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "avg_price": 731.25,
    "distribution": [
      { "label": "0-100万", "min": 0, "max": 100, "count": 523 },
      { "label": "100-200万", "min": 100, "max": 200, "count": 1890 },
      { "label": "300-500万", "min": 300, "max": 500, "count": 5432 }
    ]
  }
}
```

---

### 4.5 面积区间分布

获取房源面积在各区间的数量分布。

```
GET /api/stats/area_range
```

**请求参数**: 无

**面积区间分段规则**:

| 区间 | 标签 |
|------|------|
| 0 ≤ x < 50 | 0-50㎡ |
| 50 ≤ x < 70 | 50-70㎡ |
| 70 ≤ x < 90 | 70-90㎡ |
| 90 ≤ x < 110 | 90-110㎡ |
| 110 ≤ x < 140 | 110-140㎡ |
| 140 ≤ x < 180 | 140-180㎡ |
| 180 ≤ x < 250 | 180-250㎡ |
| x ≥ 250 | 250㎡以上 |

**响应字段说明**: 同 [4.4 价格区间](#44-价格区间分布)，`avg_price` 替换为 `avg_area`。

---

### 4.6 装修情况分布

获取各装修类型的房源数量、均价与均面积。

```
GET /api/stats/decoration
```

**请求参数**: 无

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | string | 装修类型（如：精装、简装、毛坯等） |
| `count` | int | 该装修类型房源数 |
| `avg_price` | float | 该类型平均价格 |
| `avg_area` | float | 该类型平均面积 |

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    { "name": "精装", "count": 11352, "avg_price": 669.40, "avg_area": 106.00 },
    { "name": "简装", "count": 5321, "avg_price": 512.10, "avg_area": 88.50 },
    { "name": "毛坯", "count": 1820, "avg_price": 480.30, "avg_area": 95.20 }
  ]
}
```

---

### 4.7 年份分布

获取建成年份在各时间段的分布。

```
GET /api/stats/year
```

**请求参数**: 无

**年份区间分段规则**:

| 区间 | 标签 |
|------|------|
| 1900 ≤ x < 1990 | 1990年以前 |
| 1990 ≤ x < 2000 | 1990-1999年 |
| 2000 ≤ x < 2005 | 2000-2004年 |
| 2005 ≤ x < 2010 | 2005-2009年 |
| 2010 ≤ x < 2015 | 2010-2014年 |
| x ≥ 2015 | 2015年以后 |

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `avg_year` | float | 全量平均建成年份 |
| `distribution` | array | 区间分布列表 |

---

### 4.8 户型分布

获取房源户型频次统计，返回数量最多的前 30 种户型。

```
GET /api/stats/room_type
```

**请求参数**: 无

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | string | 户型名称（如：2室1厅、3室2厅） |
| `count` | int | 该户型房源数量 |

> 按 `count` 降序排列，最多返回 30 条。

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    { "name": "2室1厅", "count": 9485 },
    { "name": "3室2厅", "count": 4520 },
    { "name": "1室1厅", "count": 3210 }
  ]
}
```

---

### 4.9 朝向分布

获取房屋朝向频次统计。

```
GET /api/stats/orientation
```

**请求参数**: 无

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | string | 朝向（如：南北、南、东西） |
| `count` | int | 该朝向房源数量 |

> 按 `count` 降序排列，最多返回 20 条。

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    { "name": "南北", "count": 11433 },
    { "name": "南", "count": 4520 },
    { "name": "东西", "count": 2180 }
  ]
}
```

---

### 4.10 楼层分布

获取房源所在楼层在各区间的分布。

```
GET /api/stats/floor
```

**请求参数**: 无

**楼层区间分段规则**:

| 区间 | 标签 |
|------|------|
| 1 ≤ x ≤ 6 | 低层(1-6层) |
| 7 ≤ x ≤ 12 | 中层(7-12层) |
| 13 ≤ x ≤ 18 | 中高层(13-18层) |
| 19 ≤ x ≤ 25 | 高层(19-25层) |
| x ≥ 26 | 超高层(26层以上) |

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `avg_floor` | float | 全量平均楼层 |
| `distribution` | array | 区间分布列表 |

---

## 5. 数据查询接口

### 5.1 房源列表

获取房源数据列表，支持**分页**、**精确筛选**、**范围筛选**、**关键词搜索**。

```
GET /api/data/list
```

#### 分页参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `page` | int | 否 | 1 | 页码，从 1 开始 |
| `page_size` | int | 否 | 20 | 每页条数，最大 200 |

#### 精确筛选参数

用于下拉框式的精确匹配筛选（可多个组合，AND 关系）：

| 参数 | 类型 | 必填 | 可选值示例 |
|------|------|------|------------|
| `市区` | string | 否 | 朝阳、海淀、丰台、东城、西城... |
| `户型` | string | 否 | 2室1厅、3室2厅、1室1厅... |
| `朝向` | string | 否 | 南北、南、东西、北... |
| `装修情况` | string | 否 | 精装、简装、毛坯... |
| `电梯` | string | 否 | 有电梯、无电梯 |

#### 范围筛选参数

用于数值字段的区间过滤（可单独使用最小值或最大值）：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `价格(万元)_min` | float | 否 | 最低总价（含），如 `300` |
| `价格(万元)_max` | float | 否 | 最高总价（含），如 `800` |
| `面积(㎡)_min` | float | 否 | 最小面积（含），如 `70` |
| `面积(㎡)_max` | float | 否 | 最大面积（含），如 `120` |
| `年份_min` | int | 否 | 最早建成年份（含），如 `2000` |
| `年份_max` | int | 否 | 最晚建成年份（含），如 `2010` |
| `楼层_min` | int | 否 | 最低楼层（含），如 `5` |
| `楼层_max` | int | 否 | 最高楼层（含），如 `20` |

#### 搜索参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `keyword` | string | 否 | 小区名称关键词，模糊匹配（不区分大小写） |

#### 响应字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| `list` | array | 当前页的房源数据列表 |
| `pagination` | object | 分页信息 |
| `pagination.page` | int | 当前页码 |
| `pagination.page_size` | int | 每页条数 |
| `pagination.total` | int | 符合筛选条件的总条数 |
| `pagination.total_pages` | int | 总页数 |
| `pagination.has_next` | bool | 是否有下一页 |
| `pagination.has_prev` | bool | 是否有上一页 |

#### 请求示例

**① 基础分页查询**:
```
GET /api/data/list?page=1&page_size=10
```

**② 组合筛选**（朝阳区 + 有电梯 + 500-1000万）:
```
GET /api/data/list?page=1&page_size=10&市区=朝阳&电梯=有电梯&价格(万元)_min=500&价格(万元)_max=1000
```

**③ 关键词搜索**（搜索小区名含"花园"的房源）:
```
GET /api/data/list?keyword=花园
```

**④ 面积范围筛选**:
```
GET /api/data/list?面积(㎡)_min=90&面积(㎡)_max=140
```

#### 响应示例

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "list": [
      {
        "市区": "朝阳",
        "小区": "育慧里一区",
        "户型": "1室0厅",
        "朝向": "西",
        "楼层": 7.0,
        "装修情况": "精装",
        "电梯": "有电梯",
        "面积(㎡)": 52.0,
        "价格(万元)": 343.0,
        "年份": 2001.0
      }
    ],
    "pagination": {
      "page": 1,
      "page_size": 10,
      "total": 23677,
      "total_pages": 2368,
      "has_next": true,
      "has_prev": false
    }
  }
}
```

---

### 5.2 筛选选项

获取所有可用筛选下拉选项，包含每个选项的名称和数量。前端可直接据此渲染下拉框，无需硬编码选项值。

```
GET /api/data/filters
```

**请求参数**: 无

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `市区` | array | 所有市区可选值 |
| `户型` | array | 所有户型可选值 |
| `朝向` | array | 所有朝向可选值 |
| `装修情况` | array | 所有装修类型可选值 |
| `电梯` | array | 电梯可选值（有电梯/无电梯） |

每个选项对象包含：

| 字段 | 类型 | 说明 |
|------|------|------|
| `label` | string | 显示文本，格式为 `选项名 (数量)` |
| `value` | string | 实际传递给接口的筛选值 |
| `count` | int | 该选项的房源数量 |

> 各选项按 `count` 降序排列。

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "市区": [
      { "label": "海淀 (2983)", "value": "海淀", "count": 2983 },
      { "label": "朝阳 (2796)", "value": "朝阳", "count": 2796 }
    ],
    "电梯": [
      { "label": "有电梯 (9339)", "value": "有电梯", "count": 9339 },
      { "label": "无电梯 (6073)", "value": "无电梯", "count": 6073 }
    ],
    "户型": [
      { "label": "2室1厅 (9485)", "value": "2室1厅", "count": 9485 },
      { "label": "3室2厅 (4520)", "value": "3室2厅", "count": 4520 }
    ],
    "朝向": [
      { "label": "南北 (11433)", "value": "南北", "count": 11433 }
    ],
    "装修情况": [
      { "label": "精装 (11352)", "value": "精装", "count": 11352 }
    ]
  }
}
```

---

## 6. 错误码说明

| HTTP 状态码 | code | message | 触发条件 |
|:--:|:--:|------|------|
| 200 | 200 | success / 登录成功 / 登出成功 | 请求成功 |
| 400 | 400 | 用户名和密码不能为空 | 登录时用户名或密码未填写 |
| 400 | 400 | 请求体不能为空 / 请求体格式错误 | 请求体不是有效 JSON |
| 401 | 401 | 用户名或密码错误 | 登录凭据不正确 |
| 404 | 404 | 接口不存在 | 访问了未定义的接口路径 |
| 500 | 500 | 服务器内部错误 | 服务端异常 |

**404 响应示例**:
```json
{
  "code": 404,
  "message": "接口不存在",
  "data": null
}
```

**500 响应示例**:
```json
{
  "code": 500,
  "message": "服务器内部错误",
  "data": null
}
```

---

## 附录 A：架构说明

### 项目结构

```
数据可视化项目/
├── 二手房数据.csv            # 原始数据集（23,677 条）
├── API接口文档.md            # 本文档
└── backend/                  # Flask 后端
    ├── app.py                # 应用入口（启动、CORS、Session、健康检查）
    ├── config.py             # 全局配置（路径、分页、统计区间等）
    ├── data_loader.py        # 数据加载模块（CSV→内存，单例模式）
    └── routes/
        ├── __init__.py       # 蓝图注册（stats / data / auth）
        ├── auth.py           # 登录认证接口（login / logout / status）
        ├── stats.py          # 统计聚合接口（10 个）
        └── data.py           # 数据查询接口（2 个）
```

### 技术栈

| 组件 | 版本 | 用途 |
|------|------|------|
| Python | 3.12 | 运行环境 |
| Flask | 3.1.3 | Web 框架 |
| Flask-Cors | 6.0.2 | 跨域支持 |
| CSV (GBK) | — | 数据存储格式 |

### 启动方式

```bash
cd backend
python app.py
```

服务启动后访问 `http://localhost:5000` 即可。

### 认证说明

当前系统采用无数据库硬编码方式，仅支持一个用户：

| 用户名 | 密码 |
|--------|------|
| `admin` | `123456` |

后续如需扩展为多用户或接入数据库，修改 `routes/auth.py` 中的 `VALID_CREDENTIALS` 字典，或接入数据库查询即可，**接口协议与前端无需任何变动**。
