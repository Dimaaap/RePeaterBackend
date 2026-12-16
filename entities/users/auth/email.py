from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

import aiosmtplib
from jinja2 import Environment, FileSystemLoader, select_autoescape

from core.config import settings

BASE_DIR = Path(__file__).resolve().parents[2]

TEMPLATES_DIR = BASE_DIR / "templates" / "emails"

template_env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=select_autoescape(['html', 'xml'])
)


class EmailService:

    @staticmethod
    def render_template(template_name: str, context: dict) -> str:
        template = template_env.get_template(template_name)

        context.setdefault("current_year", datetime.now().year)
        return template.render(**context)

    @staticmethod
    async def send_email(recipient: str, subject: str, body: str, html_body: str | None = None) -> None:
        message = EmailMessage()

        message["From"] = settings.smtp.SMTP_FROM_ADDRESS
        message["To"] = recipient
        message["Subject"] = subject

        message.set_content(body)

        if html_body:
            message.add_alternative(html_body, subtype="html")

        await aiosmtplib.send(
            message,
            hostname=settings.smtp.SMTP_HOST,
            port=settings.smtp.SMTP_PORT,
            username=settings.smtp.SMTP_USERNAME,
            password=settings.smtp.SMTP_PASSWORD,
            start_tls=settings.smtp.SMTP_STARTTLS
        )

    @classmethod
    async def send_template(
            cls,
            recipient: str,
            subject: str,
            template_name: str,
            context: dict,
            text_body: str
    ) -> None:
        html_body = cls.render_template(
            template_name=template_name,
            context=context,
        )

        await cls.send_email(
            recipient=recipient,
            subject=subject,
            body=text_body,
            html_body=html_body,
        )

    @classmethod
    async def send_verification_otp(cls, recipient: str, otp: str) -> None:
        subject = "Підтвердження електронної пошти - RePeater"

        body = f"""
        Вітаємо у RePeater!

        Для підтвердження електронної пошти введіть код:
        
        {otp}
        
        Код дійсний протягом 5 хвилин.
        
        Якщо ви не реєструвалися в RePeater,
        просто проігноруйте цей лист.
        
        З повагою,
        Команда RePeater
        """

        await cls.send_email(
            recipient=recipient,
            subject=subject,
            body=body,
        )


email_service = EmailService()