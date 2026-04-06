"""
多来源新闻数据采集模块
支持:
  - yfinance ticker.news: 港美股个股新闻（Yahoo Finance）
  - Google News RSS: 关键词搜索新闻（多语言）
  - 百度新闻: 由 baostock_data_source.py 原有逻辑承接（本模块不重复实现）
"""
import logging
import re
import time
from datetime import datetime
from typing import List, Dict, Optional
from xml.etree import ElementTree

import requests

logger = logging.getLogger(__name__)


class NewsSource:
    """多来源新闻采集器"""

    # ── yfinance: 按股票代码获取新闻 ───────────────────────
    @staticmethod
    def crawl_by_ticker(code: str, top_k: int = 10) -> str:
        """
        通过 yfinance 获取港美股个股新闻（Yahoo Finance 来源）

        Args:
            code: 股票代码（如 'AAPL'、'0700.HK'）
            top_k: 返回新闻数量

        Returns:
            格式化的新闻结果字符串
        """
        import yfinance as yf

        # 规范化港股代码
        symbol = NewsSource._normalize_symbol(code)

        logger.info("Fetching news for ticker %s via yfinance", symbol)
        ticker = yf.Ticker(symbol)

        try:
            news_list = ticker.news
        except Exception as e:
            logger.warning("yfinance news failed for %s: %s, trying SSL fallback", symbol, e)
            # SSL 兼容性处理
            try:
                import ssl
                ssl._create_default_https_context = ssl._create_unverified_context
                news_list = ticker.news
            except Exception as e2:
                logger.error("yfinance news failed even with SSL fallback for %s: %s", symbol, e2)
                # 尝试用 Google News RSS 作为后备
                google_result = NewsSource.crawl_by_keyword_google(
                    f"{symbol} stock", top_k
                )
                if google_result:
                    return google_result
                return f"获取 {symbol} 新闻失败: {e}"

        if not news_list:
            return f"未找到 {symbol} 的相关新闻。"

        results = []
        for item in news_list[:top_k]:
            content = item.get("content", {})
            if not content:
                continue

            title = content.get("title", "无标题")
            summary = content.get("summary", "")
            pub_date = content.get("pubDate", "")
            provider = content.get("provider", {})
            publisher = provider.get("displayName", "Unknown")

            # 获取链接
            link = ""
            canonical_url = content.get("canonicalUrl", {})
            if canonical_url:
                link = canonical_url.get("url", "")
            if not link:
                click_through = content.get("clickThroughUrl", {})
                if click_through:
                    link = click_through.get("url", "")

            # 格式化时间
            formatted_date = pub_date
            if pub_date:
                try:
                    dt = datetime.fromisoformat(pub_date.replace("Z", "+00:00"))
                    formatted_date = dt.strftime("%Y-%m-%d %H:%M")
                except Exception:
                    pass

            results.append({
                "title": title,
                "summary": summary,
                "link": link,
                "publisher": publisher,
                "date": formatted_date,
            })

        if not results:
            return f"未找到 {symbol} 的相关新闻。"

        # AI 分析
        results = NewsSource._enrich_with_ai(results)

        return NewsSource._format_results(results, f"{symbol} Yahoo Finance 新闻")

    # ── Google News RSS: 关键词搜索 ────────────────────────
    @staticmethod
    def crawl_by_keyword_google(
        query: str,
        top_k: int = 10,
        lang: str = "en",
        region: str = "US",
    ) -> Optional[str]:
        """
        通过 Google News RSS 按关键词搜索新闻

        Args:
            query: 搜索关键词
            top_k: 返回新闻数量
            lang: 语言代码 (en / zh-HK / zh-TW)
            region: 地区代码 (US / HK / TW)

        Returns:
            格式化的新闻结果字符串，失败时返回 None（可回退到其他来源）
        """
        import urllib.parse

        encoded_query = urllib.parse.quote(query)
        hl = lang if "-" in lang else f"{lang}-{region}"
        ceid = f"{region}:{lang.split('-')[0]}"
        rss_url = (
            f"https://news.google.com/rss/search"
            f"?q={encoded_query}&hl={hl}&gl={region}&ceid={ceid}"
        )

        logger.info("Fetching Google News RSS: %s", rss_url)

        try:
            resp = requests.get(rss_url, timeout=10, headers={
                "User-Agent": "Mozilla/5.0 (compatible; FinDataSvr/1.0)"
            })
            resp.raise_for_status()
        except Exception as e:
            logger.warning("Google News RSS failed: %s", e)
            return None  # 调用方可回退

        try:
            root = ElementTree.fromstring(resp.content)
        except ElementTree.ParseError as e:
            logger.warning("Google News RSS XML parse error: %s", e)
            return None

        # RSS 2.0 标准: channel > item
        channel = root.find("channel")
        if channel is None:
            return None

        items = channel.findall("item")
        if not items:
            return None

        results = []
        for item_elem in items[:top_k]:
            title = item_elem.findtext("title", "无标题")
            link = item_elem.findtext("link", "")
            pub_date = item_elem.findtext("pubDate", "")
            source = item_elem.findtext("source", "Google News")
            description = item_elem.findtext("description", "")

            # 清理 HTML 标签
            if description:
                description = re.sub(r"<[^>]+>", "", description).strip()

            # 格式化时间
            formatted_date = pub_date
            if pub_date:
                try:
                    # RFC 2822 格式: "Sat, 05 Apr 2025 12:00:00 GMT"
                    from email.utils import parsedate_to_datetime
                    dt = parsedate_to_datetime(pub_date)
                    formatted_date = dt.strftime("%Y-%m-%d %H:%M")
                except Exception:
                    pass

            results.append({
                "title": title,
                "summary": description[:300] if description else "",
                "link": link,
                "publisher": source,
                "date": formatted_date,
            })

        if not results:
            return None

        # AI 分析
        results = NewsSource._enrich_with_ai(results)

        return NewsSource._format_results(results, f"Google News: {query}")

    # ── 智能路由 ───────────────────────────────────────────
    @staticmethod
    def crawl_smart(
        query: str,
        code: Optional[str] = None,
        top_k: int = 10,
    ) -> str:
        """
        智能路由新闻采集

        Args:
            query: 搜索关键词
            code: 可选股票代码（传入时按 ticker 查询）
            top_k: 返回新闻数量

        Returns:
            格式化的新闻结果字符串
        """
        # 如果提供了股票代码，先尝试 yfinance
        if code:
            symbol = NewsSource._normalize_symbol(code)
            # 检查是否是港美股
            if not (symbol.upper().startswith("SH.") or symbol.upper().startswith("SZ.")):
                result = NewsSource.crawl_by_ticker(symbol, top_k)
                if result and "未找到" not in result:
                    return result

        # 尝试推断 query 是否是股票代码
        test_code = NewsSource._try_parse_code(query)
        if test_code:
            symbol = NewsSource._normalize_symbol(test_code)
            if not (symbol.upper().startswith("SH.") or symbol.upper().startswith("SZ.")):
                result = NewsSource.crawl_by_ticker(symbol, top_k)
                if result and "未找到" not in result:
                    return result

        # 关键词搜索: 先尝试 Google News RSS
        google_result = NewsSource.crawl_by_keyword_google(query, top_k)
        if google_result:
            return google_result

        # 回退提示
        return None  # 调用方可继续回退到百度搜索

    # ── 辅助方法 ───────────────────────────────────────────
    @staticmethod
    def _normalize_symbol(code: str) -> str:
        """简单的代码规范化"""
        if not code:
            return code
        raw = code.strip()
        upper = raw.upper()

        if upper.startswith("SH.") or upper.startswith("SZ."):
            return raw

        if upper.startswith("HK") and upper[2:].isdigit():
            return f"{int(upper[2:]):04d}.HK"
        if upper.startswith("HK.") and upper[3:].isdigit():
            return f"{int(upper[3:]):04d}.HK"
        if upper.endswith(".HK"):
            prefix = upper[:-3]
            if prefix.isdigit():
                return f"{int(prefix):04d}.HK"
            return upper
        if upper.isdigit() and len(upper) <= 5:
            return f"{int(upper):04d}.HK"

        return raw  # 美股直接返回

    @staticmethod
    def _try_parse_code(query: str) -> Optional[str]:
        """尝试判断 query 是否可能是股票代码"""
        q = query.strip().upper()

        # 纯数字 (1-5位) — 可能是港股
        if q.isdigit() and 1 <= len(q) <= 5:
            return q

        # xxx.HK 格式
        if q.endswith(".HK"):
            return q

        # 纯英文字母 (1-5位) — 可能是美股 ticker
        if q.isalpha() and 1 <= len(q) <= 5:
            return q

        # 前缀 HK + 数字
        if q.startswith("HK") and q[2:].isdigit():
            return q

        return None

    @staticmethod
    def _enrich_with_ai(results: List[Dict]) -> List[Dict]:
        """
        对新闻列表进行 AI 风险和情感分析

        使用每条新闻的标题+摘要作为分析输入。
        模型未配置时，分析结果为 '未分析'，不影响正常流程。
        """
        try:
            from .news_ai_analyzer import analyze_risk, analyze_sentiment
        except ImportError:
            logger.warning("无法导入 news_ai_analyzer，跳过 AI 分析")
            return results

        for r in results:
            # 拼接标题和摘要作为分析文本
            text = r.get("title", "")
            if r.get("summary"):
                text += " " + r["summary"]
            text = text.strip()

            if text:
                r["risk"] = analyze_risk(text)
                r["sentiment"] = analyze_sentiment(text)
            else:
                r["risk"] = "未分析"
                r["sentiment"] = "未分析"

        return results

    @staticmethod
    def _format_results(results: List[Dict], source_label: str) -> str:
        """格式化新闻结果为可读文本（含 AI 分析结果）"""
        output = f"来源: {source_label}\n"
        output += f"共 {len(results)} 条新闻：\n\n"

        for i, r in enumerate(results, 1):
            output += f"{i}. {r['title']}\n"
            if r.get("publisher"):
                output += f"   发布者: {r['publisher']}\n"
            if r.get("date"):
                output += f"   时间: {r['date']}\n"
            if r.get("summary"):
                summary = r["summary"][:300]
                if len(r.get("summary", "")) > 300:
                    summary += "..."
                output += f"   摘要: {summary}\n"
            if r.get("risk"):
                output += f"   风险分析: {r['risk']}\n"
            if r.get("sentiment"):
                output += f"   情感分析: {r['sentiment']}\n"
            if r.get("link"):
                output += f"   链接: {r['link']}\n"
            output += "\n"

        return output
