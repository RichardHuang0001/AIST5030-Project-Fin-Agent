"""
市场概览工具，用于MCP服务器
包含获取交易日和所有股票数据的工具
"""
import logging
from typing import Optional

from mcp.server.fastmcp import FastMCP
from src.data_source_interface import FinancialDataSource, NoDataFoundError, LoginError, DataSourceError
from src.formatting.markdown_formatter import format_df_to_markdown

logger = logging.getLogger(__name__)


def safe_market_data_fetch(
    func_name: str,
    data_source_func,
    data_type: str,
    **kwargs
) -> str:
    """
    安全的市场数据获取函数，统一处理所有异常和错误情况
    
    参数:
        func_name: 函数名称，用于日志记录
        data_source_func: 数据源函数
        data_type: 数据类型描述
        **kwargs: 传递给数据源函数的关键字参数
        
    返回:
        Markdown格式的数据表格或错误消息
    """
    try:
        # 调用数据源函数
        df = data_source_func(**kwargs)
        logger.info(f"Successfully retrieved {data_type} data.")
        return format_df_to_markdown(df)
        
    except NoDataFoundError as e:
        logger.warning(f"NoDataFoundError: {e}")
        return f"Error: {e}"
    except LoginError as e:
        logger.error(f"LoginError: {e}")
        return f"Error: Could not connect to data source. {e}"
    except DataSourceError as e:
        logger.error(f"DataSourceError: {e}")
        return f"Error: An error occurred while fetching data. {e}"
    except ValueError as e:
        logger.warning(f"ValueError: {e}")
        return f"Error: Invalid input parameter. {e}"
    except Exception as e:
        logger.exception(f"Unexpected Exception processing {func_name}: {e}")
        return f"Error: An unexpected error occurred: {e}"


def register_market_overview_tools(app: FastMCP, active_data_source: FinancialDataSource):
    """
    向MCP应用注册市场概览工具

    参数:
        app: FastMCP应用实例
        active_data_source: 活跃的金融数据源
    """

    @app.tool()
    def get_trade_dates(
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        exchange: Optional[str] = None,
    ) -> str:
        """
        获取指定范围内的交易日信息。

        参数:
            start_date: 开始日期 'YYYY-MM-DD'；默认 2015-01-01（A 股）或由数据源默认
            end_date: 结束日期 'YYYY-MM-DD'；默认当前日期
            exchange: 日历。None / CN / SSE / SZSE 表示 A 股（Baostock）；
                      港股 'XHKG' 或 'HKEX'；美股 'XNYS'（纽交所）、'XNAS'（纳斯达克）

        返回:
            每行一日，is_trading_day 为 '1' 或 '0' 的 Markdown 表
        """
        logger.info(
            "Tool 'get_trade_dates' called range %s to %s exchange=%s",
            start_date or "default",
            end_date or "default",
            exchange or "A_share",
        )

        return safe_market_data_fetch(
            "get_trade_dates",
            active_data_source.get_trade_dates,
            "交易日",
            start_date=start_date,
            end_date=end_date,
            exchange=exchange,
        )

    @app.tool()
    def get_all_stock(date: Optional[str] = None) -> str:
        """
        获取指定日期的所有股票（A股和指数）列表及其交易状态

        参数:
            date: 可选的日期，格式为'YYYY-MM-DD'。如果为None，则使用当前日期

        返回:
            列出股票代码、名称及其交易状态（1=交易中，0=停牌）的Markdown表格
        """
        logger.info(
            f"Tool 'get_all_stock' called for date={date or 'default'}")
        
        return safe_market_data_fetch(
            "get_all_stock",
            active_data_source.get_all_stock,
            "所有股票",
            date=date
        )

