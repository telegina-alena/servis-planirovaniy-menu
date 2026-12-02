from django.core.validators import MinValueValidator
from django.db import models


class Ingredient(models.Model):
    """Ингредиент, доступный на кухне."""

    name = models.CharField(
        max_length=100,
        verbose_name="Название",
    )

    unit = models.CharField(
        max_length=20,
        default="шт",
        verbose_name="Единица измерения",
    )
    is_available = models.BooleanField(
        default=True,
        verbose_name="Есть в наличии",
    )
    stock_quantity = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        verbose_name="Количество в наличии",
        help_text="Укажите количество в единицах измерения ингредиента.",
    )

    def __str__(self):
        return f"{self.name} ({self.unit})"

    def update_stock_quantity(self, quantity):
        self.stock_quantity = quantity
        self.is_available = quantity is None or quantity > 0
        self.save(update_fields=["stock_quantity", "is_available"])

    class Meta:
        verbose_name = "Ингредиент"
        verbose_name_plural = "Ингредиенты"
        ordering = ["name"]
