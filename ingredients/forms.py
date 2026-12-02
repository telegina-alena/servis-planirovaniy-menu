from django import forms

from .models import Ingredient


class IngredientStockForm(forms.ModelForm):
    class Meta:
        model = Ingredient
        fields = ["stock_quantity"]
        widgets = {
            "stock_quantity": forms.NumberInput(
                attrs={"class": "form-control", "min": "0"}
            ),
        }
        help_texts = {
            "stock_quantity": (
                "Укажите 0, если продукт закончился. "
                "Оставьте поле пустым, если запас неизвестен."
            ),
        }
