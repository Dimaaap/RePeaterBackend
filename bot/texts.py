DEFAULT_LOCALE = "uk"

TEXTS = {
    "uk": {
        "connected": "Telegram підключено до RePeater ✅\nНалаштувати нагадування: /settings",
        "bad_link": "Посилання недійсне. Створи нове в налаштуваннях RePeater",
        "not_linked": "Спершу підключи Telegram у налаштуваннях RePeater",
        "disconnected": "Telegram відключено. Підключити знову можна в налаштуваннях RePeater",
        "help": "/settings - налаштування нагадувань\n/time 19:30 - свій час\n"
                "/stop - відключити Telegram",
        "time_usage": "Напиши час у форматі ГГ:ХХ, на приклад /time 19:30",
        "settings": "⚙️ Нагадування: {status}\n🕐 Час: {time} ({timezone})\n"
                    "📅 Частота: {frequency}\n🎯 Ціль: {count}",
        "on": "увімкнені",
        "off": "вимкнені",
        "turn_on": "🔔 Увімкнути",
        "turn_off": "🔕 Вимкнути",
        "btn_time": "🕐 Час",
        "btn_freq": "📅 Частота",
        "btn_count": "🎯 Ціль",
        "btn_snooze": "⏰ Через годину",
        "back": "⬅️ Назад",
        "snoozed": "Добре, нагадаю через годину",
        "daily": "Щодня",
        "weekdays": "У будні",
        "every_other_day": "Через день",
        "weekly": "Щопонеділка",
        "reminder": "Привіт, {name}! 📚 Час повторити слова. Твоя ціль: {count}.",
        "streak": "🔥 Не переривай серію навчання!",
    },
    "en": {
        "connected": "Telegram is connected to RePeater ✅\nSet up reminders: /settings",
        "bad_link": "This link is invalid. Create a new one in RePeater settings",
        "not_linked": "Connect Telegram in RePeater settings first",
        "disconnected": "Telegram disconnected. You can reconnect in RePeater settings",
        "help": "/settings — reminder settings\n/time 19:30 — custom time\n"
                "/stop — disconnect Telegram",
        "time_usage": "Send the time as HH:MM, for example /time 19:30",
        "settings": "⚙️ Reminders: {status}\n🕐 Time: {time} ({timezone})\n"
                    "📅 Frequency: {frequency}\n🎯 Goal: {count}",
        "on": "on", "off": "off",
        "turn_on": "🔔 Turn on", "turn_off": "🔕 Turn off",
        "btn_time": "🕐 Time", "btn_freq": "📅 Frequency", "btn_count": "🎯 Goal",
        "btn_snooze": "⏰ In an hour", "back": "⬅️ Back",
        "snoozed": "OK, I'll remind you in an hour",
        "daily": "Daily", "weekdays": "Weekdays",
        "every_other_day": "Every other day", "weekly": "Mondays",
        "reminder": "Hi, {name}! 📚 Time to review your words. Your goal: {count}.",
        "streak": "🔥 Keep your learning streak going!",
    },
}

COMMANDS = {
    "uk": {
        "settings": "Налаштування нагадувань",
        "time": "Свій час нагадування",
        "help": "Довідка",
        "stop": "Відключити Telegram"
    },
    "en": {
        "settings": "Reminder settings",
        "time": "Custom reminder time",
        "help": "Help",
        "stop": "Disconnect Telegram"
    }
}


def t(locale: str | None, key: str, **kwargs) -> str:
    return TEXTS.get(locale, TEXTS[DEFAULT_LOCALE])[key].format(**kwargs)