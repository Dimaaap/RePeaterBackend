from bot.texts import t
from core.models import User

TIMES = ("08:00", "09:00", "12:00", "18:00", "20:00", "21:00")
FREQUENCIES = ("daily", "weekdays", "every_other_day", "weekly")
WORD_COUNTS = (10, 20, 30, 50)


def _button(text: str, data: str) -> dict:
    return {"text": text, "callback_data": data}

def _markup(rows: list[list[dict]]) -> dict:
    return {"inline_keyboard": rows}

def _back(locale: str) -> list[dict]:
    return [_button(t(locale, "back"), "menu")]

def main_menu(user: User) -> dict:
    enabled = user.settings is not None and user.settings.telegram_enabled

    return _markup([
        [_button(t(user.locale, "turn_off" if enabled else "turn_on"), "toggle")],
        [_button(t(user.locale, "btn_time"), "time"), _button(t(user.locale, "btn_freq"), "freq")],
        [_button(t(user.locale, "btn_count"), "count")]
    ])


def time_menu(locale: str) -> dict:
    buttons = [_button(v, f"time|{v}") for v in TIMES]
    return _markup([buttons[:3], buttons[3:], _back(locale)])


def frequency_menu(locale: str) -> dict:
    return _markup([[_button(t(locale, v), f"freq|{v}")] for v in FREQUENCIES] + [_back(locale)])


def count_menu(locale: str) -> dict:
    return _markup([[_button(str(v), f"count|{v}") for v in WORD_COUNTS], _back(locale)])


def reminder_actions(locale:str) -> dict:
    return _markup([[_button(t(locale, "btn_snooze"), "snooze")]])