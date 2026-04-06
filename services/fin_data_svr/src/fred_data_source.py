"""
FRED (Federal Reserve Economic Data) 数据源模块
提供美国利率、货币供应量、准备金等宏观经济数据
"""
import logging
import os
from typing import Optional

import pandas as pd

logger = logging.getLogger(__name__)

# FRED Series ID 映射
FRED_SERIES = {
    # 利率
    "federal_funds_rate": "FEDFUNDS",       # 联邦基金有效利率（月度）
    "prime_rate": "DPRIME",                 # 最优贷款利率（日度）
    "treasury_10y": "DGS10",               # 10 年期国债收益率（日度）
    "treasury_2y": "DGS2",                 # 2 年期国债收益率（日度）
    "treasury_30y": "DGS30",               # 30 年期国债收益率（日度）
    "treasury_3m": "DTB3",                 # 3 个月国库券利率（日度）
    # 货币供应量
    "m1": "M1SL",                           # M1 货币供应量（月度，季调）
    "m2": "M2SL",                           # M2 货币供应量（月度，季调）
    "monetary_base": "BOGMBASE",            # 货币基础 / M0 近似（双周）
    # 准备金
    "total_reserves": "TOTRESNS",           # 总准备金余额（月度，非季调）
    "required_reserves": "REQRESNS",        # 法定准备金余额（月度，非季调）— 注：2020 年 3 月后降为 0
    "excess_reserves": "EXCSRESNS",         # 超额准备金（月度）— 注：2020 年后停止更新
    # 存款利率（联邦存款保险 FDIC 加权平均）
    "savings_rate": "SAVINGSL",             # 储蓄存款余额（可近似推导利率趋势）
}

# 每个 series 的中文描述
FRED_DESCRIPTIONS = {
    "federal_funds_rate": "联邦基金有效利率",
    "prime_rate": "最优贷款利率",
    "treasury_10y": "10年期国债收益率",
    "treasury_2y": "2年期国债收益率",
    "treasury_30y": "30年期国债收益率",
    "treasury_3m": "3个月国库券利率",
    "m1": "M1货币供应量（季调）",
    "m2": "M2货币供应量（季调）",
    "monetary_base": "货币基础(M0近似)",
    "total_reserves": "总准备金余额",
    "required_reserves": "法定准备金余额",
    "excess_reserves": "超额准备金",
    "savings_rate": "储蓄存款余额",
}


class FredDataSource:
    """FRED 数据源封装类"""

    def __init__(self):
        self._fred = None

    def _get_fred(self):
        """懒加载 Fred 客户端"""
        if self._fred is not None:
            return self._fred

        api_key = os.getenv("FRED_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "FRED_API_KEY 未配置。请在 .env 文件中设置 FRED_API_KEY=<your_key>。"
                "可从 https://fred.stlouisfed.org/docs/api/api_key.html 免费申请。"
            )

        try:
            from fredapi import Fred
        except ImportError:
            raise ImportError(
                "fredapi 未安装。请运行 pip install fredapi 进行安装。"
            )

        self._fred = Fred(api_key=api_key)

        # 部分环境（Windows / 企业网络）存在 SSL 证书验证问题，
        # 这里做一次简单探测：如果默认请求失败则回退到不验证模式。
        try:
            self._fred.get_series_info("FEDFUNDS")
        except Exception:
            import ssl
            ssl._create_default_https_context = ssl._create_unverified_context
            logger.warning(
                "SSL verification failed for FRED API; falling back to unverified context."
            )

        return self._fred

    def get_series(
        self,
        indicator: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> pd.DataFrame:
        """
        获取 FRED 时间序列数据

        Args:
            indicator: 指标名称（见 FRED_SERIES 键）或直接的 FRED Series ID
            start_date: 开始日期，格式 YYYY-MM-DD（可选）
            end_date: 结束日期，格式 YYYY-MM-DD（可选）

        Returns:
            DataFrame，包含 date 和 value 列
        """
        fred = self._get_fred()

        # 解析 series_id
        series_id = FRED_SERIES.get(indicator, indicator)
        description = FRED_DESCRIPTIONS.get(indicator, indicator)

        logger.info(
            "Fetching FRED series %s (%s) from %s to %s",
            series_id, description, start_date or "default", end_date or "default",
        )

        kwargs = {}
        if start_date:
            kwargs["observation_start"] = start_date
        if end_date:
            kwargs["observation_end"] = end_date

        series = fred.get_series(series_id, **kwargs)

        if series is None or series.empty:
            raise ValueError(f"FRED 未返回数据：{series_id} ({description})")

        df = series.reset_index()
        df.columns = ["date", "value"]
        df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.strftime("%Y-%m-%d")
        df["indicator"] = description
        df["series_id"] = series_id

        # 重排列
        df = df[["date", "indicator", "series_id", "value"]]

        logger.info("Retrieved %d rows for FRED series %s", len(df), series_id)
        return df

    def get_us_interest_rates(
        self,
        rate_type: str = "federal_funds_rate",
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> pd.DataFrame:
        """获取美国利率数据"""
        valid_types = [
            "federal_funds_rate", "prime_rate",
            "treasury_10y", "treasury_2y", "treasury_30y", "treasury_3m",
        ]
        if rate_type not in valid_types:
            raise ValueError(
                f"无效的 rate_type: {rate_type}。有效选项: {valid_types}"
            )
        return self.get_series(rate_type, start_date, end_date)

    def get_us_money_supply(
        self,
        indicator: str = "m2",
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> pd.DataFrame:
        """获取美国货币供应量数据（M1/M2/M0 近似）"""
        valid = ["m1", "m2", "monetary_base"]
        if indicator not in valid:
            raise ValueError(
                f"无效的 indicator: {indicator}。有效选项: {valid}"
            )
        return self.get_series(indicator, start_date, end_date)

    def get_us_reserve_balances(
        self,
        indicator: str = "total_reserves",
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> pd.DataFrame:
        """获取美国准备金数据"""
        valid = ["total_reserves", "required_reserves", "excess_reserves"]
        if indicator not in valid:
            raise ValueError(
                f"无效的 indicator: {indicator}。有效选项: {valid}"
            )
        return self.get_series(indicator, start_date, end_date)
