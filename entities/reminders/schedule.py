from datetime import date, datetime, time, timedelta

from core.models import User
from core.models.user_notification_settings import NotificationChannel, NotificationType

SEND_WINDOW = timedelta(hours=1)


def is_reminder_day(frequency: str, day: date) -> bool:
    if frequency == "weekdays":
        return day.weekday() < 5
    if frequency == "every_other_day":
        return day.toordinal() % 2 == 0
    if frequency == "weekly":
        return day.weekday() == 0

    return True


def is_type_enabled(user: User, notification_type: NotificationType) -> bool:
    rows = [r for r in user.notification_settings
            if r.notification_type == notification_type
            and r.channel == NotificationChannel.TELEGRAM]
    return not rows or any(r.is_enabled for r in rows)


def due_date(now: datetime, reminder_time: time, frequency: str) -> date | None:
    for day in (now.date(), now.date() - timedelta(days=1)):
        start = datetime.combine(day, reminder_time, tzinfo=now.tzinfo)

        if start <= now < start + SEND_WINDOW and is_reminder_day(frequency, day):
            return day

    return None


def sent_key(user_id: str, day: date) -> str:
    return f"reminder:{user_id}:{day.isoformat()}"