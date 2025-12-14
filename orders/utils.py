"""Утилиты для работы с заказами."""
from django.core.mail import send_mail
from django.conf import settings


def send_order_confirmation_email(order):
    """
    Отправляет email уведомление пользователю о создании заказа.

    Args:
        order: Объект Order
    """
    user_email = order.user.email
    if not user_email:
        return  # Пропускаем, если у пользователя нет email

    subject = f"Заказ #{order.id} создан"
    message = f"""
Здравствуйте, {order.user.username}!

Ваш заказ #{order.id} успешно создан.

Детали заказа:
- Статус: {order.get_status_display()}
- Общая стоимость: {order.total_price} ₽
- Адрес доставки: {order.shipping_address}

Спасибо за покупку!
"""
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user_email],
        fail_silently=True,
    )


def send_order_notification_to_admin(order):
    """
    Отправляет email уведомление администратору о новом заказе.

    Args:
        order: Объект Order
    """
    admin_email = getattr(settings, "ADMIN_EMAIL", None)
    if not admin_email:
        return  # Пропускаем, если не указан email администратора

    subject = f"Новый заказ #{order.id}"
    message = f"""
Новый заказ создан:

- ID заказа: #{order.id}
- Пользователь: {order.user.username} ({order.user.email})
- Статус: {order.get_status_display()}
- Общая стоимость: {order.total_price} ₽
- Адрес доставки: {order.shipping_address}
- Дата создания: {order.created_at}
"""
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[admin_email],
        fail_silently=True,
    )

