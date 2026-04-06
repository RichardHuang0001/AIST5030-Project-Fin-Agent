"""
新闻爬虫工具模块
提供新闻搜索和爬取功能：
  - crawl_news: 智能路由新闻采集（A 股走百度，港美股走 yfinance/Google）
  - crawl_stock_news: 按股票代码获取个股新闻（yfinance Yahoo Finance）
"""

import logging
from typing import Optional
from mcp.server.fastmcp import FastMCP
from ..data_source_interface import FinancialDataSource

logger = logging.getLogger(__name__)

def register_news_crawler_tools(app: FastMCP, data_source: FinancialDataSource):
    """
    注册新闻爬虫工具

    Args:
        app: FastMCP应用实例
        data_source: 数据源实例
    """

    @app.tool()
    def crawl_news(query: str, top_k: int = 10) -> str:
        """
        智能路由新闻采集

        根据查询内容自动选择最佳新闻来源：
        - 港美股代码（如 AAPL、0700.HK）→ Yahoo Finance 个股新闻
        - 自由关键词 → Google News RSS（优先） / 百度新闻（备选）
        - A 股相关查询 → 百度新闻搜索

        Args:
            query: 搜索查询词或股票代码，如 "AAPL"、"0700.HK"、"Apple earnings"、"嘉友国际" 等
            top_k: 返回的新闻数量，默认为10条

        Returns:
            格式化的新闻结果字符串，包含标题、摘要、链接等信息
        """
        try:
            logger.info(f"crawl_news 开始，查询: {query}, 数量: {top_k}")

            # 首先尝试智能路由（yfinance / Google News）
            from ..news_source import NewsSource
            smart_result = NewsSource.crawl_smart(query=query, top_k=top_k)

            if smart_result:
                logger.info(f"智能路由成功返回新闻，长度: {len(smart_result)}")
                return smart_result

            # 回退到百度新闻（原有逻辑）
            logger.info("智能路由未返回结果，回退到百度新闻搜索")
            result = data_source.crawl_news(query, top_k)
            logger.info(f"百度新闻搜索完成，返回结果长度: {len(result)}")
            return result

        except Exception as e:
            logger.error(f"爬取新闻时出错: {e}")
            return f"爬取新闻时出错: {str(e)}"

    @app.tool()
    def crawl_stock_news(code: str, top_k: int = 10) -> str:
        """
        按股票代码获取个股新闻（来源：Yahoo Finance）

        直接通过 yfinance 获取指定股票的最新新闻，适合港股和美股。
        返回 Yahoo Finance 聚合的新闻，包含标题、发布者、时间、摘要和链接。

        Args:
            code: 股票代码，如 'AAPL'、'MSFT'、'0700.HK'、'700'、'BABA'
            top_k: 返回的新闻数量，默认为10条

        Returns:
            格式化的新闻结果字符串

        Example:
            >>> crawl_stock_news("AAPL", 5)
            "来源: AAPL Yahoo Finance 新闻
             共 5 条新闻：

             1. Apple Reports Record Q1 Revenue
                发布者: Reuters
                时间: 2024-01-25 16:30
                摘要: Apple Inc. reported record first-quarter revenue...
                链接: https://finance.yahoo.com/..."
        """
        try:
            logger.info(f"crawl_stock_news 开始，代码: {code}, 数量: {top_k}")

            from ..news_source import NewsSource
            result = NewsSource.crawl_by_ticker(code, top_k)

            logger.info(f"个股新闻获取完成，返回结果长度: {len(result)}")
            return result

        except Exception as e:
            logger.error(f"获取个股新闻时出错: {e}")
            return f"获取个股新闻时出错: {str(e)}"