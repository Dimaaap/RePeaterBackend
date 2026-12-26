from bot.texts import t
from core.models import User
from entities.user_settings.crud import ensure_user_settings


def settings_text(user: User) -> str:
    prefs = ensure_user_settings(user)
    reminder_time = prefs.reminder_time.strftime("%H:%M") if prefs.reminder_time else "-"

    return t(user.locale, "settings",
             status=t(user.locale, "on" if prefs.telegram_enabled else "off"),
             time=reminder_time,
             timezone=prefs.timezone,
             frequency=t(user.locale, prefs.reminder_frequency or "daily"),
             count=prefs.daily_words_count or 20
             )