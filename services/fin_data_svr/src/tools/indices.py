"""
指数相关工具，用于MCP服务器
包含获取指数成分股的工具
"""
import logging
from typing import Optional

from mcp.server.fastmcp import FastMCP
from src.data_source_interface import FinancialDataSource
from src.tools.base import call_index_constituent_tool, safe_data_source_call

logger = logging.getLogger(__name__)


def register_index_tools(app: FastMCP, active_data_source: FinancialDataSource):
    """
    向MCP应用注册指数相关工具

    参数:
        app: FastMCP应用实例
        active_data_source: 活跃的金融数据源
    """

    @app.tool()
    def get_stock_industry(code: Optional[str] = None, date: Optional[str] = None) -> str:
        """
        获取行业分类数据。

        参数:
            code: A 股如 'sh.600000'；港股/美股如 '0700.HK'、'AAPL'（港美必须带 code，不支持全市场）。
            date: 可选，A 股 Baostock 查询日期 'YYYY-MM-DD'；港美股忽略。

        返回:
            行业分类 Markdown 表或错误信息
        """
        logger.info(
            "Tool 'get_stock_industry' called for code=%s, date=%s",
            code or "all",
            date or "latest",
        )
        return safe_data_source_call(
            "get_stock_industry",
            active_data_source.get_stock_industry,
            "行业",
            code=code,
            date=date,
        )

    @app.tool()
    def get_sz50_stocks(date: Optional[str] = None) -> str:
        """
        获取指定日期的深证50指数成分股数据

        参数:
            date: 可选的日期，格式为'YYYY-MM-DD'。如果为None，则使用最新可用日期

        返回:
            包含深证50指数成分股的Markdown表格或错误消息
        """
        return call_index_constituent_tool(
            "get_sz50_stocks",
            active_data_source.get_sz50_stocks,
            "深证50",
            date
        )

    @app.tool()
    def get_hs300_stocks(date: Optional[str] = None) -> str:
        """
        获取指定日期的沪深300指数成分股数据

        参数:
            date: 可选的日期，格式为'YYYY-MM-DD'。如果为None，则使用最新可用日期

        返回:
            包含沪深300指数成分股的Markdown表格或错误消息
        """
        return call_index_constituent_tool(
            "get_hs300_stocks",
            active_data_source.get_hs300_stocks,
            "沪深300",
            date
        )

    @app.tool()
    def get_zz500_stocks(date: Optional[str] = None) -> str:
        """
        获取指定日期的中证500指数成分股数据

        参数:
            date: 可选的日期，格式为'YYYY-MM-DD'。如果为None，则使用最新可用日期

        返回:
            包含中证500指数成分股的Markdown表格或错误消息
        """
        return call_index_constituent_tool(
            "get_zz500_stocks",
            active_data_source.get_zz500_stocks,
            "中证500",
            date
        )

    @app.tool()
    def get_index_constituents(symbol: str) -> str:
        """
        获取港股恒生或美股标普500成分股列表（非 A 股 CSI 指数；A 股请用 get_hs300_stocks 等）。

        参数:
            symbol: '^HSI' 或 'HSI'（恒生指数）；'SPY'、'^GSPC'、'SP500'（标普500，数据来自公开维基表）

        返回:
            成分股 Markdown 表；恒生成分依赖 akshare，请确保已安装。
        """
        return safe_data_source_call(
            "get_index_constituents",
            active_data_source.get_index_constituents,
            "指数成分",
            symbol=symbol,
        )
