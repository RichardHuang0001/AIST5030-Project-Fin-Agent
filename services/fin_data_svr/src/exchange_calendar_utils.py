"""
交易所交易日历（港股/美股），基于 exchange_calendars。
输出列与 Baostock query_trade_dates 对齐：calendar_date, is_trading_day ('1'/'0')。
"""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

import pandas as pd

logger = logging.getLogger(__name__)

# exchange_calendars 日历名
_EXCHANGE_ALIASES = {
    "XHKG": "XHKG",
    "HKEX": "XHKG",
    "HK": "XHKG",
    "HKG": "XHKG",
    "XNYS": "XNYS",
    "NYSE": "XNYS",
    "XNAS": "XNAS",
    "NASDAQ": "XNAS",
    "NASD": "XNAS",
}


def normalize_exchange_calendar_name(exchange: str) -> str:
    if not exchange or not str(exchange).strip():
        raise ValueError("exchange is required for non-A-share trade calendar")
    key = str(exchange).strip().upper()
    if key in _EXCHANGE_ALIASES:
        return _EXCHANGE_ALIASES[key]
    # assume already a valid exchange_calendars key
    return key


def is_a_share_calendar_exchange(exchange: Optional[str]) -> bool:
    """None / 空 / CN / A_SHARE / SSE / SZSE 等视为 A 股（走 Baostock）。"""
    if exchange is None:
        return True
    s = str(exchange).strip().upper()
    if not s:
        return True
    return s in ("CN", "A_SHARE", "ASHARE", "SSE", "SZSE", "SHSZ", "XSHG", "XSHE")


def get_exchange_trade_dates(
    exchange: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> pd.DataFrame:
    """
    返回区间内每个自然日是否交易日，列：calendar_date, is_trading_day。
    """
    import exchange_calendars as ecals

    cal_name = normalize_exchange_calendar_name(exchange)
    if start_date is None:
        start_date = "2015-01-01"
    if end_date is None:
        end_date = datetime.now().strftime("%Y-%m-%d")

    try:
        cal = ecals.get_calendar(cal_name)
    except Exception as e:
        logger.exception("Failed to load calendar %s", cal_name)
        raise ValueError(
            f"Unknown or unsupported exchange calendar: {exchange!r} ({cal_name}). "
            f"Try XHKG, XNYS, or XNAS."
        ) from e

    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)
    rows = []
    for d in pd.date_range(start=start.normalize(), end=end.normalize(), freq="D"):
        is_td = bool(cal.is_session(pd.Timestamp(d)))
        rows.append(
            {
                "calendar_date": d.strftime("%Y-%m-%d"),
                "is_trading_day": "1" if is_td else "0",
            }
        )
    return pd.DataFrame(rows)
