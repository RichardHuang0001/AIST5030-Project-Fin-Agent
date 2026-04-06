# MCP 工具汇总

> 本文档列出 `fin_data_svr` 项目中所有已注册的 MCP 工具，共计 **40 个**。
> 
> 工具在 `mcp_server.py` 中通过 9 个注册函数分模块注入到 `FastMCP` 应用。

---

## 目录

1. [股票市场数据 (stock_market)](#1-股票市场数据-stock_market) — 4 个工具
2. [财务报表 (financial_reports)](#2-财务报表-financial_reports) — 11 个工具
3. [指数 (indices)](#3-指数-indices) — 5 个工具
4. [市场概览 (market_overview)](#4-市场概览-market_overview) — 2 个工具
5. [中国宏观经济 (macroeconomic)](#5-中国宏观经济-macroeconomic) — 5 个工具
6. [日期工具 (date_utils)](#6-日期工具-date_utils) — 2 个工具
7. [分析工具 (analysis)](#7-分析工具-analysis) — 1 个工具
8. [新闻爬虫 (news_crawler)](#8-新闻爬虫-news_crawler) — 2 个工具
9. [港美宏观 & 业绩 (macroeconomic_hk_us)](#9-港美宏观--业绩-macroeconomic_hk_us) — 8 个工具

---

## 1. 股票市场数据 (stock_market)

> 源文件: `src/tools/stock_market.py` · 注册函数: `register_stock_market_tools`

### 1.1 `get_historical_k_data`

**功能**: 获取股票历史 K 线（OHLCV）数据。A 股走 Baostock，港美股走 yfinance。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `code` | `str` | ✅ | — | A 股如 `sh.600000`；港股如 `0700.HK`；美股如 `AAPL` |
| `start_date` | `str` | ✅ | — | 开始日期 `YYYY-MM-DD` |
| `end_date` | `str` | ✅ | — | 结束日期 `YYYY-MM-DD` |
| `frequency` | `str` | ❌ | `"d"` | `d`/`w`/`m`/`5`/`15`/`30`/`60` |
| `adjust_flag` | `str` | ❌ | `"3"` | `1` 前复权 / `2` 后复权 / `3` 不复权 |
| `fields` | `List[str]` | ❌ | `None` | 自定义字段列表 |

**调用示例**:
```python
get_historical_k_data(code="sh.600000", start_date="2024-01-01", end_date="2024-03-31")
get_historical_k_data(code="AAPL", start_date="2024-01-01", end_date="2024-03-31", adjust_flag="1")
```

---

### 1.2 `get_stock_basic_info`

**功能**: 获取股票基本信息。A 股走 Baostock，港美股走 yfinance。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `code` | `str` | ✅ | — | 股票代码 |
| `fields` | `List[str]` | ❌ | `None` | 如 `['code', 'code_name', 'industry']` |

**调用示例**:
```python
get_stock_basic_info(code="0700.HK")
get_stock_basic_info(code="sh.600000", fields=["code", "code_name", "industry"])
```

---

### 1.3 `get_dividend_data`

**功能**: 获取分红记录。A 股走 Baostock（预案/除权），港美股按年份过滤历史分红。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `code` | `str` | ✅ | — | 股票代码 |
| `year` | `str` | ✅ | — | 4 位年份如 `2023` |
| `year_type` | `str` | ❌ | `"report"` | `report`（预案公告）/ `operate`（除权除息） |

**调用示例**:
```python
get_dividend_data(code="sh.600000", year="2023")
get_dividend_data(code="AAPL", year="2024")
```

---

### 1.4 `get_adjust_factor_data`

**功能**: 获取 A 股复权因子（仅 Baostock）。港美股不支持。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `code` | `str` | ✅ | — | A 股股票代码 |
| `start_date` | `str` | ✅ | — | 开始日期 `YYYY-MM-DD` |
| `end_date` | `str` | ✅ | — | 结束日期 `YYYY-MM-DD` |

**调用示例**:
```python
get_adjust_factor_data(code="sh.600000", start_date="2024-01-01", end_date="2024-03-31")
```

---

## 2. 财务报表 (financial_reports)

> 源文件: `src/tools/financial_reports.py` · 注册函数: `register_financial_report_tools`

### 2.1 `get_profit_data`

**功能**: 获取 A 股季度盈利能力数据（ROE、净利润率等）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `code` | `str` | ✅ | A 股代码如 `sh.600000` |
| `year` | `str` | ✅ | 4 位年份 |
| `quarter` | `int` | ✅ | 季度 1–4 |

**调用示例**:
```python
get_profit_data(code="sh.600000", year="2023", quarter=4)
```

---

### 2.2 `get_operation_data`

**功能**: 获取 A 股季度营运能力数据（周转率等）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `code` | `str` | ✅ | A 股代码 |
| `year` | `str` | ✅ | 4 位年份 |
| `quarter` | `int` | ✅ | 季度 1–4 |

**调用示例**:
```python
get_operation_data(code="sh.600000", year="2023", quarter=4)
```

---

### 2.3 `get_growth_data`

**功能**: 获取 A 股季度成长能力数据（同比增长率等）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `code` | `str` | ✅ | A 股代码 |
| `year` | `str` | ✅ | 4 位年份 |
| `quarter` | `int` | ✅ | 季度 1–4 |

**调用示例**:
```python
get_growth_data(code="sh.600000", year="2023", quarter=4)
```

---

### 2.4 `get_balance_data`

**功能**: 获取 A 股季度资产负债表 / 偿债能力数据（流动比率、资产负债率等）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `code` | `str` | ✅ | A 股代码 |
| `year` | `str` | ✅ | 4 位年份 |
| `quarter` | `int` | ✅ | 季度 1–4 |

**调用示例**:
```python
get_balance_data(code="sh.600000", year="2023", quarter=4)
```

---

### 2.5 `get_cash_flow_data`

**功能**: 获取 A 股季度现金流量数据（CFO / 营业收入比率等）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `code` | `str` | ✅ | A 股代码 |
| `year` | `str` | ✅ | 4 位年份 |
| `quarter` | `int` | ✅ | 季度 1–4 |

**调用示例**:
```python
get_cash_flow_data(code="sh.600000", year="2023", quarter=4)
```

---

### 2.6 `get_dupont_data`

**功能**: 获取 A 股季度杜邦分析数据（ROE 分解）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `code` | `str` | ✅ | A 股代码 |
| `year` | `str` | ✅ | 4 位年份 |
| `quarter` | `int` | ✅ | 季度 1–4 |

**调用示例**:
```python
get_dupont_data(code="sh.600000", year="2023", quarter=4)
```

---

### 2.7 `get_performance_express_report`

**功能**: 获取 A 股业绩快报数据（仅特定情况下公司需发布）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `code` | `str` | ✅ | A 股代码 |
| `start_date` | `str` | ✅ | 报告发布开始日期 `YYYY-MM-DD` |
| `end_date` | `str` | ✅ | 报告发布结束日期 `YYYY-MM-DD` |

**调用示例**:
```python
get_performance_express_report(code="sh.600000", start_date="2023-01-01", end_date="2023-12-31")
```

---

### 2.8 `get_forecast_report`

**功能**: 获取 A 股业绩预告数据（仅特定情况下公司需发布）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `code` | `str` | ✅ | A 股代码 |
| `start_date` | `str` | ✅ | 报告发布开始日期 `YYYY-MM-DD` |
| `end_date` | `str` | ✅ | 报告发布结束日期 `YYYY-MM-DD` |

**调用示例**:
```python
get_forecast_report(code="sh.600000", start_date="2023-01-01", end_date="2023-12-31")
```

---

### 2.9 `get_income_statement`

**功能**: 获取港美股利润表（yfinance），列结构与 A 股 Baostock 不同。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `code` | `str` | ✅ | — | 如 `AAPL`、`0700.HK` |
| `period` | `str` | ❌ | `"quarterly"` | `quarterly` / `annual` |

**调用示例**:
```python
get_income_statement(code="AAPL", period="annual")
```

---

### 2.10 `get_balance_sheet_statement`

**功能**: 获取港美股资产负债表（yfinance）。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `code` | `str` | ✅ | — | 如 `AAPL`、`0700.HK` |
| `period` | `str` | ❌ | `"quarterly"` | `quarterly` / `annual` |

**调用示例**:
```python
get_balance_sheet_statement(code="0700.HK", period="quarterly")
```

---

### 2.11 `get_cash_flow_statement`

**功能**: 获取港美股现金流量表（yfinance）。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `code` | `str` | ✅ | — | 如 `AAPL`、`0700.HK` |
| `period` | `str` | ❌ | `"quarterly"` | `quarterly` / `annual` |

**调用示例**:
```python
get_cash_flow_statement(code="AAPL", period="quarterly")
```

---

## 3. 指数 (indices)

> 源文件: `src/tools/indices.py` · 注册函数: `register_index_tools`

### 3.1 `get_stock_industry`

**功能**: 获取行业分类数据。A 股支持全市场查询，港美股须提供 code（不支持全市场）。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `code` | `str` | ❌ | `None` | 股票代码；A 股不传则返回全市场行业分类 |
| `date` | `str` | ❌ | `None` | A 股查询日期 `YYYY-MM-DD`；港美股忽略 |

**调用示例**:
```python
get_stock_industry()  # A 股全市场行业
get_stock_industry(code="AAPL")  # 美股个股行业
```

---

### 3.2 `get_sz50_stocks`

**功能**: 获取深证 50 指数成分股数据（仅 A 股）。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `date` | `str` | ❌ | `None` | 日期 `YYYY-MM-DD`，默认最新 |

**调用示例**:
```python
get_sz50_stocks(date="2024-03-01")
```

---

### 3.3 `get_hs300_stocks`

**功能**: 获取沪深 300 指数成分股数据（仅 A 股）。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `date` | `str` | ❌ | `None` | 日期 `YYYY-MM-DD`，默认最新 |

**调用示例**:
```python
get_hs300_stocks(date="2024-03-01")
```

---

### 3.4 `get_zz500_stocks`

**功能**: 获取中证 500 指数成分股数据（仅 A 股）。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `date` | `str` | ❌ | `None` | 日期 `YYYY-MM-DD`，默认最新 |

**调用示例**:
```python
get_zz500_stocks(date="2024-03-01")
```

---

### 3.5 `get_index_constituents`

**功能**: 获取港股恒生指数或美股标普 500 成分股列表。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `symbol` | `str` | ✅ | `^HSI`/`HSI`（恒生）；`SPY`/`^GSPC`/`SP500`（标普500） |

**调用示例**:
```python
get_index_constituents(symbol="HSI")
get_index_constituents(symbol="SPY")
```

---

## 4. 市场概览 (market_overview)

> 源文件: `src/tools/market_overview.py` · 注册函数: `register_market_overview_tools`

### 4.1 `get_trade_dates`

**功能**: 获取指定范围内的交易日信息，支持 A 股 / 港股 / 美股日历。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `start_date` | `str` | ❌ | `None` | 开始日期 `YYYY-MM-DD` |
| `end_date` | `str` | ❌ | `None` | 结束日期 `YYYY-MM-DD` |
| `exchange` | `str` | ❌ | `None` | `None`/`CN` = A 股；`XHKG`/`HKEX` = 港股；`XNYS`/`XNAS` = 美股 |

**调用示例**:
```python
get_trade_dates(start_date="2024-01-01", end_date="2024-03-31")
get_trade_dates(start_date="2024-01-01", end_date="2024-03-31", exchange="XHKG")
```

---

### 4.2 `get_all_stock`

**功能**: 获取指定日期的全部 A 股及指数列表和交易状态（仅 A 股）。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `date` | `str` | ❌ | `None` | 日期 `YYYY-MM-DD`，默认当前日期 |

**调用示例**:
```python
get_all_stock(date="2024-03-01")
```

---

## 5. 中国宏观经济 (macroeconomic)

> 源文件: `src/tools/macroeconomic.py` · 注册函数: `register_macroeconomic_tools`
> 
> 数据源: Baostock（仅覆盖中国境内数据）

### 5.1 `get_deposit_rate_data`

**功能**: 获取中国基准存款利率数据（活期、定期）。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `start_date` | `str` | ❌ | `None` | 开始日期 `YYYY-MM-DD` |
| `end_date` | `str` | ❌ | `None` | 结束日期 `YYYY-MM-DD` |

**调用示例**:
```python
get_deposit_rate_data(start_date="2020-01-01", end_date="2024-12-31")
```

---

### 5.2 `get_loan_rate_data`

**功能**: 获取中国基准贷款利率数据。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `start_date` | `str` | ❌ | `None` | 开始日期 `YYYY-MM-DD` |
| `end_date` | `str` | ❌ | `None` | 结束日期 `YYYY-MM-DD` |

**调用示例**:
```python
get_loan_rate_data(start_date="2020-01-01", end_date="2024-12-31")
```

---

### 5.3 `get_required_reserve_ratio_data`

**功能**: 获取中国存款准备金率数据。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `start_date` | `str` | ❌ | `None` | 开始日期 `YYYY-MM-DD` |
| `end_date` | `str` | ❌ | `None` | 结束日期 `YYYY-MM-DD` |
| `year_type` | `str` | ❌ | `"0"` | `0` 公告日期 / `1` 生效日期 |

**调用示例**:
```python
get_required_reserve_ratio_data(start_date="2020-01-01", end_date="2024-12-31", year_type="0")
```

---

### 5.4 `get_money_supply_data_month`

**功能**: 获取中国月度货币供应量数据（M0、M1、M2）。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `start_date` | `str` | ❌ | `None` | 开始日期 `YYYY-MM` |
| `end_date` | `str` | ❌ | `None` | 结束日期 `YYYY-MM` |

**调用示例**:
```python
get_money_supply_data_month(start_date="2024-01", end_date="2024-12")
```

---

### 5.5 `get_money_supply_data_year`

**功能**: 获取中国年度货币供应量数据（M0、M1、M2 年末余额）。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `start_date` | `str` | ❌ | `None` | 开始年份 `YYYY` |
| `end_date` | `str` | ❌ | `None` | 结束年份 `YYYY` |

**调用示例**:
```python
get_money_supply_data_year(start_date="2020", end_date="2024")
```

---

## 6. 日期工具 (date_utils)

> 源文件: `src/tools/date_utils.py` · 注册函数: `register_date_utils_tools`

### 6.1 `get_latest_trading_date`

**功能**: 获取最近一个交易日（≤ 今天），支持多市场日历。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `exchange` | `str` | ❌ | `None` | `None` = A 股；`XHKG`/`HKEX` = 港股；`XNYS`/`XNAS` = 美股 |

**调用示例**:
```python
get_latest_trading_date()  # A 股
get_latest_trading_date(exchange="XNYS")  # 美股纽交所
```

---

### 6.2 `get_market_analysis_timeframe`

**功能**: 获取适合市场分析的时间范围，基于当前真实日期。分析前应先调用此工具。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `period` | `str` | ❌ | `"recent"` | `recent`（1–2 月）/ `quarter`（季度）/ `half_year`（半年）/ `year`（一年） |

**调用示例**:
```python
get_market_analysis_timeframe(period="quarter")
```

---

## 7. 分析工具 (analysis)

> 源文件: `src/tools/analysis.py` · 注册函数: `register_analysis_tools`

### 7.1 `get_stock_analysis`

**功能**: 生成数据驱动的股票分析报告（非投资建议）。A 股用 Baostock 季报指标，港美股用 yfinance 报表摘要 + 行情。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `code` | `str` | ✅ | — | 股票代码 |
| `analysis_type` | `str` | ❌ | `"fundamental"` | `fundamental`（基本面）/ `technical`（技术面）/ `comprehensive`（综合） |

**调用示例**:
```python
get_stock_analysis(code="sh.600000", analysis_type="comprehensive")
get_stock_analysis(code="AAPL", analysis_type="fundamental")
```

---

## 8. 新闻爬虫 (news_crawler)

> 源文件: `src/tools/news_crawler.py` · 注册函数: `register_news_crawler_tools`
> 
> 所有来源的新闻均送入 Qwen 风险/情感分析模型（可选，未配置时优雅降级）。

### 8.1 `crawl_news`

**功能**: 智能路由新闻采集。港美股代码 → Yahoo Finance；关键词 → Google News RSS → 百度新闻（备选）。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `query` | `str` | ✅ | — | 搜索词或股票代码，如 `"AAPL"`、`"嘉友国际"` |
| `top_k` | `int` | ❌ | `10` | 返回新闻条数 |

**调用示例**:
```python
crawl_news(query="AAPL", top_k=5)
crawl_news(query="Apple earnings")
```

---

### 8.2 `crawl_stock_news`

**功能**: 按股票代码获取个股新闻（来源：Yahoo Finance），适合港股和美股。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `code` | `str` | ✅ | — | 股票代码，如 `AAPL`、`0700.HK` |
| `top_k` | `int` | ❌ | `10` | 返回新闻条数 |

**调用示例**:
```python
crawl_stock_news(code="AAPL", top_k=5)
crawl_stock_news(code="0700.HK")
```

---

## 9. 港美宏观 & 业绩 (macroeconomic_hk_us)

> 源文件: `src/tools/macroeconomic_hk_us.py` · 注册函数: `register_hk_us_macroeconomic_tools`

### 9.1 `get_us_interest_rate`

**功能**: 获取美国利率数据（来源：FRED 美联储）。需要 `FRED_API_KEY` 环境变量。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `rate_type` | `str` | ❌ | `"federal_funds_rate"` | 见下表 |
| `start_date` | `str` | ❌ | `None` | 开始日期 `YYYY-MM-DD` |
| `end_date` | `str` | ❌ | `None` | 结束日期 `YYYY-MM-DD` |

**`rate_type` 可选值**:

| 值 | 含义 |
|---|---|
| `federal_funds_rate` | 联邦基金有效利率（月度） |
| `prime_rate` | 最优贷款利率（日度） |
| `treasury_10y` | 10 年期国债收益率 |
| `treasury_2y` | 2 年期国债收益率 |
| `treasury_30y` | 30 年期国债收益率 |
| `treasury_3m` | 3 个月国库券利率 |

**调用示例**:
```python
get_us_interest_rate(rate_type="treasury_10y", start_date="2024-01-01", end_date="2024-12-31")
```

---

### 9.2 `get_us_money_supply`

**功能**: 获取美国货币供应量数据（M1/M2/M0 近似，来源：FRED）。需要 `FRED_API_KEY`。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `indicator` | `str` | ❌ | `"m2"` | `m1` / `m2` / `monetary_base` |
| `start_date` | `str` | ❌ | `None` | 开始日期 `YYYY-MM-DD` |
| `end_date` | `str` | ❌ | `None` | 结束日期 `YYYY-MM-DD` |

**调用示例**:
```python
get_us_money_supply(indicator="m2", start_date="2024-01-01", end_date="2024-12-31")
```

---

### 9.3 `get_us_reserve_balances`

**功能**: 获取美国准备金余额数据（来源：FRED）。需要 `FRED_API_KEY`。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `indicator` | `str` | ❌ | `"total_reserves"` | `total_reserves` / `required_reserves` / `excess_reserves` |
| `start_date` | `str` | ❌ | `None` | 开始日期 `YYYY-MM-DD` |
| `end_date` | `str` | ❌ | `None` | 结束日期 `YYYY-MM-DD` |

> **注**: `required_reserves` 自 2020-03 后降为 0；`excess_reserves` 自 2020 年后停止更新。

**调用示例**:
```python
get_us_reserve_balances(indicator="total_reserves", start_date="2024-01-01", end_date="2024-12-31")
```

---

### 9.4 `get_hk_macro_indicator`

**功能**: 获取香港宏观经济指标数据（来源：AkShare / 东方财富）。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `indicator` | `str` | ❌ | `"cpi"` | 见下表 |

**`indicator` 可选值**:

| 值 | 含义 |
|---|---|
| `cpi` | 消费者物价指数 |
| `cpi_ratio` | 消费者物价指数年率 |
| `unemployment` | 失业率 |
| `gdp` | GDP |
| `gdp_ratio` | GDP 同比 |
| `building_volume` | 楼宇买卖合约数量 |
| `building_amount` | 楼宇买卖合约成交金额 |
| `trade_diff_ratio` | 商品贸易差额年率 |
| `ppi` | 制造业 PPI 年率 |
| `interbank_rate` | 人民币香港银行同业拆息 |

**调用示例**:
```python
get_hk_macro_indicator(indicator="unemployment")
get_hk_macro_indicator(indicator="interbank_rate")
```

---

### 9.5 `get_us_macro_indicator`

**功能**: 获取美国宏观经济指标数据（来源：AkShare / 金十数据 / 东方财富）。利率/货币供应量建议用 FRED 工具。

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `indicator` | `str` | ❌ | `"gdp"` | 见下表 |

**`indicator` 可选值**:

| 值 | 含义 |
|---|---|
| `gdp` | GDP |
| `cpi_monthly` | CPI 月率 |
| `cpi_yoy` | CPI 年率 |
| `core_cpi` | 核心 CPI 月率 |
| `unemployment` | 失业率 |
| `non_farm` | 非农就业人数 |
| `adp_employment` | ADP 就业人数 |
| `ppi` | PPI |
| `initial_jobless` | 初请失业金人数 |
| `retail_sales` | 零售销售月率 |
| `ism_pmi` | ISM 制造业 PMI |
| `consumer_confidence` | 谘商会消费者信心指数 |

**调用示例**:
```python
get_us_macro_indicator(indicator="non_farm")
get_us_macro_indicator(indicator="cpi_yoy")
```

---

### 9.6 `get_earnings_calendar`

**功能**: 获取港美股财报日历 / 业绩发布时间表，含历史和未来 EPS 实际值与预期值（替代 A 股业绩快报）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `code` | `str` | ✅ | 如 `AAPL`、`0700.HK` |

**调用示例**:
```python
get_earnings_calendar(code="AAPL")
```

---

### 9.7 `get_analyst_estimates`

**功能**: 获取港美股分析师预期数据（EPS/Revenue 预期及趋势），替代 A 股业绩预告。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `code` | `str` | ✅ | 如 `AAPL`、`0700.HK` |

**调用示例**:
```python
get_analyst_estimates(code="AAPL")
```

---

### 9.8 `get_stock_splits_dividends_history`

**功能**: 获取港美股拆股和分红历史记录（替代 A 股复权因子）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `code` | `str` | ✅ | 如 `AAPL`、`0700.HK` |

**调用示例**:
```python
get_stock_splits_dividends_history(code="AAPL")
```

---

## 附录：数据源与环境变量

### 数据源对照

| 数据源 | 覆盖市场 | 依赖包 |
|--------|----------|--------|
| Baostock | A 股（行情、财务、宏观） | `baostock` |
| yfinance | 港股、美股（行情、财务、分红、新闻） | `yfinance` |
| FRED API | 美国宏观（利率、货币、准备金） | `fredapi` |
| AkShare | 港美宏观指标、恒生成分 | `akshare` |
| exchange-calendars | 多市场交易日历 | `exchange-calendars` |
| 百度新闻 / Google News | 新闻采集 | `beautifulsoup4`, `requests` |
| Qwen 模型 | AI 风险/情感分析（可选） | `transformers`, `peft` |

### 环境变量

| 变量名 | 必填 | 说明 |
|--------|------|------|
| `FRED_API_KEY` | ❌ | FRED API 密钥，用于美国利率/M1M2/准备金 |
| `FINANCE_QWEN_BASE_MODEL` | ❌ | Qwen 基础模型路径 |
| `QWEN_RISK_MODEL_DIR` | ❌ | Qwen 风险分析模型目录 |
| `QWEN_SENTIMENT_MODEL_DIR` | ❌ | Qwen 情感分析模型目录 |

### 路由规则

代码以 `sh.` / `sz.` 开头 → `BaostockDataSource`，其它 → `YFinanceDataSource`。

港股代码自动规范化：`700` → `0700.HK`，`700.HK` → `0700.HK`，`hk700` / `HK.700` → `0700.HK`。
