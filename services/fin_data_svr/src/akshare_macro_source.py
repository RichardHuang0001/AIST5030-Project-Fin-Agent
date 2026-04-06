"""
AkShare 宏观经济数据源模块
提供香港和美国的宏观经济指标数据（CPI、GDP、失业率、同业拆息等）
"""
import logging
from typing import Optional

import pandas as pd

logger = logging.getLogger(__name__)


# ── 香港宏观指标注册表 ──────────────────────────────────────────
HK_INDICATORS = {
    "cpi": {
        "func": "macro_china_hk_cpi",
        "desc": "香港消费者物价指数",
    },
    "cpi_ratio": {
        "func": "macro_china_hk_cpi_ratio",
        "desc": "香港消费者物价指数年率",
    },
    "unemployment": {
        "func": "macro_china_hk_rate_of_unemployment",
        "desc": "香港失业率",
    },
    "gdp": {
        "func": "macro_china_hk_gbp",
        "desc": "香港GDP",
    },
    "gdp_ratio": {
        "func": "macro_china_hk_gbp_ratio",
        "desc": "香港GDP同比",
    },
    "building_volume": {
        "func": "macro_china_hk_building_volume",
        "desc": "香港楼宇买卖合约数量",
    },
    "building_amount": {
        "func": "macro_china_hk_building_amount",
        "desc": "香港楼宇买卖合约成交金额",
    },
    "trade_diff_ratio": {
        "func": "macro_china_hk_trade_diff_ratio",
        "desc": "香港商品贸易差额年率",
    },
    "ppi": {
        "func": "macro_china_hk_ppi",
        "desc": "香港制造业PPI年率",
    },
    "interbank_rate": {
        "func": "macro_china_hk_market_info",
        "desc": "人民币香港银行同业拆息",
    },
}

# ── 美国宏观指标注册表 ──────────────────────────────────────────
US_INDICATORS = {
    "gdp": {
        "func": "macro_usa_gdp_monthly",
        "desc": "美国GDP",
    },
    "cpi_monthly": {
        "func": "macro_usa_cpi_monthly",
        "desc": "美国CPI月率",
    },
    "cpi_yoy": {
        "func": "macro_usa_cpi_yoy",
        "desc": "美国CPI年率",
    },
    "core_cpi": {
        "func": "macro_usa_core_cpi_monthly",
        "desc": "美国核心CPI月率",
    },
    "unemployment": {
        "func": "macro_usa_unemployment_rate",
        "desc": "美国失业率",
    },
    "non_farm": {
        "func": "macro_usa_non_farm",
        "desc": "美国非农就业人数",
    },
    "adp_employment": {
        "func": "macro_usa_adp_employment",
        "desc": "美国ADP就业人数",
    },
    "ppi": {
        "func": "macro_usa_ppi",
        "desc": "美国PPI",
    },
    "initial_jobless": {
        "func": "macro_usa_initial_jobless",
        "desc": "美国初请失业金人数",
    },
    "retail_sales": {
        "func": "macro_usa_retail_sales",
        "desc": "美国零售销售月率",
    },
    "ism_pmi": {
        "func": "macro_usa_ism_pmi",
        "desc": "美国ISM制造业PMI",
    },
    "consumer_confidence": {
        "func": "macro_usa_cb_consumer_confidence",
        "desc": "美国谘商会消费者信心指数",
    },
}


class AkShareMacroSource:
    """AkShare 宏观经济数据源封装"""

    @staticmethod
    def _call_akshare(func_name: str, **kwargs) -> pd.DataFrame:
        """通用 akshare 调用入口"""
        try:
            import akshare as ak
        except ImportError:
            raise ImportError(
                "akshare 未安装。请运行 pip install akshare 进行安装。"
            )

        func = getattr(ak, func_name, None)
        if func is None:
            raise ValueError(f"akshare 中未找到函数: {func_name}")

        logger.info("Calling akshare.%s(%s)", func_name, kwargs or "")
        df = func(**kwargs)

        if df is None or df.empty:
            raise ValueError(f"akshare.{func_name} 未返回数据")

        logger.info("Retrieved %d rows from akshare.%s", len(df), func_name)
        return df

    # ── 香港宏观 ─────────────────────────────────────────────
    def get_hk_macro(self, indicator: str = "cpi") -> pd.DataFrame:
        """
        获取香港宏观经济指标

        Args:
            indicator: 指标名称，可选:
                cpi, cpi_ratio, unemployment, gdp, gdp_ratio,
                building_volume, building_amount, trade_diff_ratio,
                ppi, interbank_rate

        Returns:
            DataFrame
        """
        info = HK_INDICATORS.get(indicator)
        if info is None:
            valid = list(HK_INDICATORS.keys())
            raise ValueError(
                f"无效的香港宏观指标: {indicator}。有效选项: {valid}"
            )

        df = self._call_akshare(info["func"])
        # 添加 indicator 列便于识别
        df.insert(0, "indicator", info["desc"])
        return df

    def get_hk_interbank_rate(self) -> pd.DataFrame:
        """获取人民币香港银行同业拆息（类似存贷款利率基准）"""
        return self.get_hk_macro("interbank_rate")

    # ── 美国宏观 ─────────────────────────────────────────────
    def get_us_macro(self, indicator: str = "gdp") -> pd.DataFrame:
        """
        获取美国宏观经济指标（通过 akshare）

        Args:
            indicator: 指标名称，可选:
                gdp, cpi_monthly, cpi_yoy, core_cpi, unemployment,
                non_farm, adp_employment, ppi, initial_jobless,
                retail_sales, ism_pmi, consumer_confidence

        Returns:
            DataFrame
        """
        info = US_INDICATORS.get(indicator)
        if info is None:
            valid = list(US_INDICATORS.keys())
            raise ValueError(
                f"无效的美国宏观指标: {indicator}。有效选项: {valid}"
            )

        df = self._call_akshare(info["func"])
        return df

    # ── 便利方法列表 ─────────────────────────────────────────
    @staticmethod
    def list_hk_indicators() -> list:
        """列出所有可用的香港宏观指标"""
        return [
            {"indicator": k, "description": v["desc"]}
            for k, v in HK_INDICATORS.items()
        ]

    @staticmethod
    def list_us_indicators() -> list:
        """列出所有可用的美国宏观指标"""
        return [
            {"indicator": k, "description": v["desc"]}
            for k, v in US_INDICATORS.items()
        ]
