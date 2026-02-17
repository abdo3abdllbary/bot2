# utils/helpers.py
import discord
from datetime import datetime, timedelta
import re
from config import EMBED_COLOR_SUCCESS, EMBED_COLOR_ERROR, EMBED_COLOR_WARNING, EMBED_COLOR_INFO

def create_embed(title, description, color=EMBED_COLOR_INFO, footer=None, thumbnail=None):
    """إنشاء Embed بشكل موحد"""
    embed = discord.Embed(
        title=title,
        description=description,
        color=color,
        timestamp=datetime.utcnow()
    )
    embed.set_footer(text=footer or "بوت الإدارة")
    if thumbnail:
        embed.set_thumbnail(url=thumbnail)
    return embed

def parse_time(time_str):
    """تحويل نص زمني مثل 10s, 5m, 2h, 1d إلى timedelta"""
    units = {
        "s": "seconds",
        "m": "minutes",
        "h": "hours",
        "d": "days",
        "w": "weeks"
    }
    match = re.match(r"(\d+)([smhdw])", time_str.lower())
    if not match:
        return None
    amount, unit = match.groups()
    kwargs = {units[unit]: int(amount)}
    return timedelta(**kwargs)

def format_timedelta(td):
    """تنسيق timedelta لقراءة سهلة"""
    seconds = int(td.total_seconds())
    periods = [
        ('أسبوع', 604800),
        ('يوم', 86400),
        ('ساعة', 3600),
        ('دقيقة', 60),
        ('ثانية', 1)
    ]
    parts = []
    for period_name, period_seconds in periods:
        if seconds >= period_seconds:
            period_value, seconds = divmod(seconds, period_seconds)
            # معالجة الجمع في اللغة العربية (بسيطة)
            if period_value == 1:
                unit = period_name
            elif period_value == 2:
                unit = period_name + "ين" if period_name in ['يوم', 'ساعة'] else period_name + "ان"
            elif 3 <= period_value <= 10:
                unit = period_name + "ات" if period_name in ['يوم', 'ساعة'] else period_name + "ات"
            else:
                unit = period_name  # جمع مؤنث سالم أو غيره
            parts.append(f"{period_value} {unit}")
    return " و ".join(parts) if parts else "0 ثانية"
