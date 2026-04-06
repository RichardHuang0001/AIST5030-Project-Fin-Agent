"""
港美股宏观经济 & 业绩相关工具，用于 MCP 服务器
包含：
  - 美国利率/货币供应量/准备金（FRED API）
  - 香港宏观指标（AkShare）
  - 美国宏观指标（AkShare）
  - 港美股财报日历 / 分析师预期 / 拆股分红历史（yfinance）
"""
import logging
from typing import Optional

from mcp.server.fastmcp import FastMCP
from src.data_source_interface import FinancialDataSource
from src.formatting.markdown_formatter import format_df_to_markdown

logger = logging.getLogger(__name__)


def _safe_call(tool_name: str, func, *args, **kwargs) -> str:
    """通用安全调用封装"""
    try:
        result = func(*args, **kwargs)
        if hasattr(result, 'to_markdown'):
            # 是 DataFrame
            return format_df_to_markdown(result)
        elif isinstance(result, str):
            return result
        else:
            return str(result)
    except EnvironmentError as e:
        logger.warning("EnvironmentError in %s: %s", tool_name, e)
        return f"Error: {e}"
    except ImportError as e:
        logger.warning("ImportError in %s: %s", tool_name, e)
        return f"Error: {e}"
    except ValueError as e:
        logger.warning("ValueError in %s: %s", tool_name, e)
        return f"Error: 参数错误 - {e}"
    except Exception as e:
        logger.exception("Unexpected error in %s: %s", tool_name, e)
        return f"Error: 发生意外错误 - {e}"


def register_hk_us_macroeconomic_tools(
    app: FastMCP,
    active_data_source: FinancialDataSource,
):
    """
    向 MCP 应用注册香港/美国宏观经济及业绩相关工具

    参数:
        app: FastMCP 应用实例
        active_data_source: 活跃的金融数据源
    """

    # ── FRED: 美国利率 ──────────────────────────────────────
    @app.tool()
    def get_us_interest_rate(
        rate_type: str = "federal_funds_rate",
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> str:
        """
        获取美国利率数据（来源：FRED 美联储）

        参数:
            rate_type: 利率类型。有效选项:
                - 'federal_funds_rate': 联邦基金有效利率（月度）
                - 'prime_rate': 最优贷款利率（日度）
                - 'treasury_10y': 10年期国债收益率
                - 'treasury_2y': 2年期国债收益率
                - 'treasury_30y': 30年期国债收益率
                - 'treasury_3m': 3个月国库券利率
            start_date: 可选开始日期，格式 'YYYY-MM-DD'
            end_date: 可选结束日期，格式 'YYYY-MM-DD'

        返回:
            Markdown 表格或错误消息

        注意:
            需要配置 FRED_API_KEY 环境变量
        """
        from src.fred_data_source import FredDataSource
        fred = FredDataSource()
        return _safe_call(
            "get_us_interest_rate",
            fred.get_us_interest_rates,
            rate_type=rate_type,
            start_date=start_date,
            end_date=end_date,
        )

    # ── FRED: 美国货币供应量 ────────────────────────────────
    @app.tool()
    def get_us_money_supply(
        indicator: str = "m2",
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> str:
        """
        获取美国货币供应量数据（M1/M2/M0 近似，来源：FRED 美联储）

        参数:
            indicator: 指标类型。有效选项:
                - 'm1': M1 货币供应量（现金+活期存款+旅行支票+其他支票存款）
                - 'm2': M2 货币供应量（M1+储蓄存款+小额定存+货币市场基金）
                - 'monetary_base': 货币基础 / M0 近似（流通中现金+银行准备金）
            start_date: 可选开始日期，格式 'YYYY-MM-DD'
            end_date: 可选结束日期，格式 'YYYY-MM-DD'

        返回:
            Markdown 表格或错误消息

        注意:
            需要配置 FRED_API_KEY 环境变量
        """
        from src.fred_data_source import FredDataSource
        fred = FredDataSource()
        return _safe_call(
            "get_us_money_supply",
            fred.get_us_money_supply,
            indicator=indicator,
            start_date=start_date,
            end_date=end_date,
        )

    # ── FRED: 美国准备金 ────────────────────────────────────
    @app.tool()
    def get_us_reserve_balances(
        indicator: str = "total_reserves",
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> str:
        """
        获取美国准备金余额数据（来源：FRED 美联储）

        参数:
            indicator: 指标类型。有效选项:
                - 'total_reserves': 总准备金余额
                - 'required_reserves': 法定准备金余额（注：2020年3月后降为0）
                - 'excess_reserves': 超额准备金（注：2020年后停止更新）
            start_date: 可选开始日期，格式 'YYYY-MM-DD'
            end_date: 可选结束日期，格式 'YYYY-MM-DD'

        返回:
            Markdown 表格或错误消息

        注意:
            需要配置 FRED_API_KEY 环境变量
        """
        from src.fred_data_source import FredDataSource
        fred = FredDataSource()
        return _safe_call(
            "get_us_reserve_balances",
            fred.get_us_reserve_balances,
            indicator=indicator,
            start_date=start_date,
            end_date=end_date,
        )

    # ── AkShare: 香港宏观指标 ───────────────────────────────
    @app.tool()
    def get_hk_macro_indicator(indicator: str = "cpi") -> str:
        """
        获取香港宏观经济指标数据（来源：AkShare / 东方财富）

        参数:
            indicator: 指标名称。有效选项:
                - 'cpi': 消费者物价指数
                - 'cpi_ratio': 消费者物价指数年率
                - 'unemployment': 失业率
                - 'gdp': GDP
                - 'gdp_ratio': GDP同比
                - 'building_volume': 楼宇买卖合约数量
                - 'building_amount': 楼宇买卖合约成交金额
                - 'trade_diff_ratio': 商品贸易差额年率
                - 'ppi': 制造业PPI年率
                - 'interbank_rate': 人民币香港银行同业拆息（含各期限利率）

        返回:
            Markdown 表格或错误消息
        """
        from src.akshare_macro_source import AkShareMacroSource
        source = AkShareMacroSource()
        return _safe_call(
            "get_hk_macro_indicator",
            source.get_hk_macro,
            indicator=indicator,
        )

    # ── AkShare: 美国宏观指标 ───────────────────────────────
    @app.tool()
    def get_us_macro_indicator(indicator: str = "gdp") -> str:
        """
        获取美国宏观经济指标数据（来源：AkShare / 金十数据 / 东方财富）
        注意：利率/货币供应量请使用 get_us_interest_rate / get_us_money_supply 工具（FRED 来源更权威）

        参数:
            indicator: 指标名称。有效选项:
                - 'gdp': GDP
                - 'cpi_monthly': CPI月率
                - 'cpi_yoy': CPI年率
                - 'core_cpi': 核心CPI月率
                - 'unemployment': 失业率
                - 'non_farm': 非农就业人数
                - 'adp_employment': ADP就业人数
                - 'ppi': PPI
                - 'initial_jobless': 初请失业金人数
                - 'retail_sales': 零售销售月率
                - 'ism_pmi': ISM制造业PMI
                - 'consumer_confidence': 谘商会消费者信心指数

        返回:
            Markdown 表格或错误消息
        """
        from src.akshare_macro_source import AkShareMacroSource
        source = AkShareMacroSource()
        return _safe_call(
            "get_us_macro_indicator",
            source.get_us_macro,
            indicator=indicator,
        )

    # ── yfinance: 港美股财报日历 ────────────────────────────
    @app.tool()
    def get_earnings_calendar(code: str) -> str:
        """
        获取港美股财报日历/业绩发布时间表（替代 A 股业绩快报/业绩预告）

        参数:
            code: 股票代码（如 'AAPL'、'0700.HK'）

        返回:
            包含历史和未来财报日期的 Markdown 表格或错误消息

        说明:
            港美股没有 A 股式"业绩快报/业绩预告"制度。
            此工具返回公司的财报发布日历（Earnings Dates），
            包含历史和未来的 EPS 实际值与预期值。
        """
        import yfinance as yf
        import pandas as pd

        def _fetch():
            from src.yfinance_data_source import YFinanceDataSource
            yfs = YFinanceDataSource()
            symbol = yfs._normalize_symbol(code)
            ticker = yf.Ticker(symbol)

            # 获取 earnings_dates
            try:
                earnings_dates = ticker.earnings_dates
            except Exception:
                earnings_dates = None

            if earnings_dates is None or earnings_dates.empty:
                raise ValueError(f"未找到 {symbol} 的财报日历数据")

            df = earnings_dates.reset_index()
            df.insert(0, "code", symbol)

            # 格式化日期列
            date_col = df.columns[1]  # 通常是 'Earnings Date'
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce").dt.strftime("%Y-%m-%d %H:%M")

            return df

        return _safe_call("get_earnings_calendar", _fetch)

    # ── yfinance: 分析师预期 ────────────────────────────────
    @app.tool()
    def get_analyst_estimates(code: str) -> str:
        """
        获取港美股分析师预期数据（EPS/Revenue 预期，替代 A 股业绩预告）

        参数:
            code: 股票代码（如 'AAPL'、'0700.HK'）

        返回:
            包含分析师预期的 Markdown 表格或错误消息

        说明:
            港美股没有 A 股式"业绩预告"制度。
            此工具返回 Wall Street 分析师对公司未来盈利的预期数据。
        """
        import yfinance as yf
        import pandas as pd

        def _fetch():
            from src.yfinance_data_source import YFinanceDataSource
            yfs = YFinanceDataSource()
            symbol = yfs._normalize_symbol(code)
            ticker = yf.Ticker(symbol)

            results = []

            # EPS 预期
            try:
                eps_est = ticker.earnings_estimate
                if eps_est is not None and not eps_est.empty:
                    df_eps = eps_est.reset_index()
                    df_eps.insert(0, "code", symbol)
                    df_eps.insert(1, "type", "EPS Estimate")
                    results.append(df_eps)
            except Exception as e:
                logger.debug("Failed to get earnings_estimate for %s: %s", symbol, e)

            # Revenue 预期
            try:
                rev_est = ticker.revenue_estimate
                if rev_est is not None and not rev_est.empty:
                    df_rev = rev_est.reset_index()
                    df_rev.insert(0, "code", symbol)
                    df_rev.insert(1, "type", "Revenue Estimate")
                    results.append(df_rev)
            except Exception as e:
                logger.debug("Failed to get revenue_estimate for %s: %s", symbol, e)

            # EPS 趋势
            try:
                eps_trend = ticker.eps_trend
                if eps_trend is not None and not eps_trend.empty:
                    df_trend = eps_trend.reset_index()
                    df_trend.insert(0, "code", symbol)
                    df_trend.insert(1, "type", "EPS Trend")
                    results.append(df_trend)
            except Exception as e:
                logger.debug("Failed to get eps_trend for %s: %s", symbol, e)

            if not results:
                raise ValueError(f"未找到 {symbol} 的分析师预期数据")

            # 逐个格式化并合并文本
            output_parts = []
            for df in results:
                type_name = df["type"].iloc[0]
                output_parts.append(f"### {type_name}\n")
                output_parts.append(format_df_to_markdown(df))
                output_parts.append("\n")

            return "\n".join(output_parts)

        return _safe_call("get_analyst_estimates", _fetch)

    # ── yfinance: 拆股分红历史 ──────────────────────────────
    @app.tool()
    def get_stock_splits_dividends_history(code: str) -> str:
        """
        获取港美股的拆股和分红历史记录（替代 A 股复权因子）

        参数:
            code: 股票代码（如 'AAPL'、'0700.HK'）

        返回:
            包含拆股和分红历史的 Markdown 表格或错误消息

        说明:
            港美股没有 Baostock 式"复权因子"。此工具返回公司历史上的
            拆股（Stock Split）和分红（Dividend）记录。
            如需复权价格，请在 get_historical_k_data 中使用 adjust_flag='1'（前复权）或 '2'（后复权）。
        """
        import yfinance as yf
        import pandas as pd

        def _fetch():
            from src.yfinance_data_source import YFinanceDataSource
            yfs = YFinanceDataSource()
            symbol = yfs._normalize_symbol(code)
            ticker = yf.Ticker(symbol)

            output_parts = []

            # 拆股历史
            try:
                splits = ticker.splits
                if splits is not None and not splits.empty:
                    df_splits = splits.reset_index()
                    df_splits.columns = ["date", "split_ratio"]
                    df_splits["date"] = pd.to_datetime(df_splits["date"], errors="coerce").dt.strftime("%Y-%m-%d")
                    df_splits.insert(0, "code", symbol)
                    df_splits.insert(1, "type", "Stock Split")
                    output_parts.append("### 拆股历史 (Stock Splits)\n")
                    output_parts.append(format_df_to_markdown(df_splits))
                    output_parts.append("\n")
                else:
                    output_parts.append("### 拆股历史\n无拆股记录。\n")
            except Exception as e:
                output_parts.append(f"### 拆股历史\n获取失败: {e}\n")

            # 分红历史
            try:
                divs = ticker.dividends
                if divs is not None and not divs.empty:
                    df_divs = divs.reset_index()
                    df_divs.columns = ["date", "dividend"]
                    df_divs["date"] = pd.to_datetime(df_divs["date"], errors="coerce").dt.strftime("%Y-%m-%d")
                    df_divs.insert(0, "code", symbol)
                    # 只显示最近 20 条
                    if len(df_divs) > 20:
                        df_divs = df_divs.tail(20)
                        output_parts.append("### 分红历史（最近20条）\n")
                    else:
                        output_parts.append("### 分红历史\n")
                    output_parts.append(format_df_to_markdown(df_divs))
                    output_parts.append("\n")
                else:
                    output_parts.append("### 分红历史\n无分红记录。\n")
            except Exception as e:
                output_parts.append(f"### 分红历史\n获取失败: {e}\n")

            if not output_parts:
                raise ValueError(f"未找到 {symbol} 的拆股/分红历史数据")

            return "\n".join(output_parts)

        return _safe_call("get_stock_splits_dividends_history", _fetch)
