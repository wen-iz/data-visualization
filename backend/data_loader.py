# -*- coding: utf-8 -*-
"""
    数据加载与预处理模块
    从 SQLite 数据库中读取二手房数据，替代原来基于 CSV 文件的读取方式
    采用单例模式，应用启动时将全部数据加载到内存供后续查询使用
"""
from database import fetch_all


class DataLoader:
    """
        数据加载器类
        采用单例模式，整个应用生命周期内只加载一次数据到内存
        数据来源从 CSV 文件变更为 SQLite 数据库
    """

    _instance = None
    _data = None

    def __new__(cls):
        """单例模式：确保全局只有一个数据加载器实例"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load_data(self):
        """
            从数据库加载全部房源数据到内存
            如果数据已加载过则直接返回，避免重复读取
            返回：
                list[dict]: 包含所有房源数据的字典列表
        """
        if self._data is not None:
            return self._data

        print('[数据加载] 正在从数据库读取数据...')

        # 从数据库查询所有二手房数据
        # 字段名映射为与原来 CSV 一致的格式，确保已有代码零改动
        rows = fetch_all(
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
               FROM house_data"""
        )

        self._data = rows
        print(f'[数据加载] 成功从数据库加载 {len(rows)} 条数据')
        return self._data

    def get_data(self):
        """
            获取所有已加载的数据
            返回：
                list[dict]: 房源数据列表
        """
        if self._data is None:
            self.load_data()
        return self._data

    def get_total_count(self):
        """
            获取数据总条数
            返回：
                int: 总条数
        """
        return len(self.get_data())

    def reload_data(self):
        """
            强制重新加载数据（从数据库重新读取）
        """
        self._data = None
        return self.load_data()


# 创建全局数据加载器实例（应用启动时自动加载）
data_loader = DataLoader()
