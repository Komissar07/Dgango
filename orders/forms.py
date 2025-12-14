"""Формы для оформления заказов."""
from django import forms


class CheckoutForm(forms.Form):
    """
    Форма для оформления заказа.

    Содержит поля для данных доставки и выбора способа оплаты.
    """

    full_name = forms.CharField(max_length=255)
    phone = forms.CharField(max_length=50)
    city = forms.CharField(max_length=100)
    address = forms.CharField(widget=forms.Textarea)
    payment_method = forms.ChoiceField(
        choices=[("debit", "Debit Card"), ("wallet", "Digital Wallet"), ("cod", "Cash On Delivery")],
        initial="debit",
        widget=forms.RadioSelect,
    )

