
from django import forms
from django.db import transaction

from .models import Dish
from ingredients.models import Ingredient
from meals.models import Meal


class DishFilterForm(forms.Form):
    """Форма фильтрации блюд."""

    q = forms.CharField(
        required=False,
        label="Поиск по названию",
        max_length=200,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Введите название блюда",
            }
        ),
    )

    meal = forms.ModelChoiceField(
        queryset=Meal.objects.order_by("name"),
        required=False,
        label="Приём пищи",
        empty_label="Все приёмы пищи",
        widget=forms.Select(
            attrs={"class": "form-select"}
        ),
    )

    max_calories = forms.IntegerField(
        required=False,
        min_value=0,
        label="Максимальная калорийность",
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "min": "0",
            }
        ),
    )

    sort = forms.ChoiceField(
        required=False,
        label="Сортировка",
        choices=[
            ("name", "По названию"),
            ("calories", "По калорийности"),
            ("meal", "По приёму пищи"),
        ],
        initial="name",
        widget=forms.Select(
            attrs={"class": "form-select"}
        ),
    )


class DishCreateForm(forms.ModelForm):
    """Форма создания и редактирования блюда."""

    ingredients = forms.ModelMultipleChoiceField(
        queryset=Ingredient.objects.order_by("name"),
        required=False,
        label="Ингредиенты",
        widget=forms.SelectMultiple(
            attrs={"class": "form-select"}
        ),
    )

    class Meta:
        model = Dish
        fields = [
            "name",
            "calories",
            "meal",
        ]

        labels = {
            "name": "Название блюда",
            "calories": "Калорийность",
            "meal": "Приём пищи",
        }

        widgets = {
            "name": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "calories": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": "1",
                }
            ),
            "meal": forms.Select(
                attrs={"class": "form-select"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            self.fields["ingredients"].initial = (
                self.instance.ingredients.all()
            )

    def _save_m2m(self):
        super()._save_m2m()
        self.instance.ingredients.set(self.cleaned_data["ingredients"])

    def save(self, commit=True):
        if not commit:
            return super().save(commit=False)

        with transaction.atomic():
            return super().save()


class DishQuantitiesForm(forms.Form):
    """Запасы ингредиентов и нормы расхода для одного блюда."""

    def __init__(self, recipe, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.recipe = recipe
        for item in recipe:
            for record, field_name in (
                (item, "quantity_per_portion"),
                (item.ingredient, "stock_quantity"),
            ):
                model_field = record._meta.get_field(field_name)
                self.fields[f"{field_name}_{item.pk}"] = model_field.formfield(
                    initial=getattr(record, field_name),
                    validators=model_field.validators,
                    label=f"{model_field.verbose_name.capitalize()}, {item.ingredient.unit}",
                    widget=forms.NumberInput(attrs={"class": "form-control"}),
                )

    def ingredient_fields(self):
        for item in self.recipe:
            yield (
                item.ingredient.name,
                self[f"quantity_per_portion_{item.pk}"],
                self[f"stock_quantity_{item.pk}"],
            )

    @transaction.atomic
    def save(self):
        changed_fields = self.data.keys() & set(self.changed_data)
        for item in self.recipe:
            quantity_field = f"quantity_per_portion_{item.pk}"
            stock_field = f"stock_quantity_{item.pk}"

            if quantity_field in changed_fields:
                item.quantity_per_portion = self.cleaned_data[quantity_field]
                item.save(update_fields=["quantity_per_portion"])

            if stock_field in changed_fields:
                item.ingredient.update_stock_quantity(self.cleaned_data[stock_field])
