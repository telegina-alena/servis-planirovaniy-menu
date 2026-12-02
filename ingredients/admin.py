
from django.contrib import admin

from .models import Ingredient


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "unit",
        "stock_quantity",
        "is_available",
    )

    search_fields = ("name",)

    list_filter = ("unit", "is_available")

    ordering = ("name",)

    list_per_page = 20
