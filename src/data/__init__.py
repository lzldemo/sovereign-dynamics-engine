"""
数据模块
========
提供系统所需的静态数据资源。
"""
from src.data.countries import (
    COUNTRIES_BY_REGION,
    get_all_countries,
    get_region_for_country,
    get_country_count
)

__all__ = [
    "COUNTRIES_BY_REGION",
    "get_all_countries",
    "get_region_for_country",
    "get_country_count"
]
