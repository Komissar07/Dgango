"""Модели для управления товарами и категориями."""
from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    """
    Модель категории товаров.

    Поддерживает иерархическую структуру через поле parent.
    Автоматически генерирует slug из названия при сохранении.

    Attributes:
        name: Название категории
        slug: URL-friendly идентификатор (уникальный)
        parent: Родительская категория (для вложенности)
        created_at: Дата создания
        updated_at: Дата последнего обновления
    """

    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    parent = models.ForeignKey(
        "self", related_name="children", on_delete=models.CASCADE, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        """
        Сохраняет категорию, автоматически генерируя slug из названия.

        Args:
            *args: Позиционные аргументы
            **kwargs: Именованные аргументы
        """
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        """
        Возвращает строковое представление категории.

        Returns:
            Название категории
        """
        return self.name


class Product(models.Model):
    """
    Модель товара.

    Хранит информацию о товаре: название, описание, цену, категорию,
    изображение, статус активности и остаток на складе.

    Attributes:
        name: Название товара
        slug: URL-friendly идентификатор (уникальный)
        description: Описание товара
        price: Цена товара (Decimal, до 10 цифр, 2 знака после запятой)
        category: Связь с категорией (ForeignKey)
        image: Изображение товара
        is_active: Флаг активности товара
        stock: Остаток на складе
        created_at: Дата создания
        updated_at: Дата последнего обновления
    """

    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(Category, related_name="products", on_delete=models.PROTECT)
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    stock = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        """
        Сохраняет товар, автоматически генерируя slug из названия.

        Args:
            *args: Позиционные аргументы
            **kwargs: Именованные аргументы
        """
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        """
        Возвращает строковое представление товара.

        Returns:
            Название товара
        """
        return self.name
