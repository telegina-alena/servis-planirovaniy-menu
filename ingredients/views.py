from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import IngredientStockForm
from .models import Ingredient


def ingredients(request):
    """Отобразить список всех ингредиентов."""

    ingredients_list = Ingredient.objects.all()

    context = {
        "ingredients": ingredients_list,
    }

    return render(
        request,
        "ingredients/ingredient_list.html",
        context,
    )


def ingredient_detail(request, ingredient_id):
    """Отобразить ингредиент и обновить его запас."""

    ingredient = Ingredient.objects.filter(
        id=ingredient_id
    ).first()

    if ingredient is None:
        return render(request, "ingredients/ingredient_detail.html", status=404)

    form = IngredientStockForm(
        request.POST if request.method == "POST" else None,
        instance=ingredient,
    )
    if request.method == "POST" and form.is_valid():
        if form.has_changed():
            ingredient.update_stock_quantity(form.cleaned_data["stock_quantity"])
        messages.success(request, "Количество сохранено.")
        return redirect("ingredients:ingredient_detail", ingredient_id=ingredient.pk)

    context = {
        "ingredient": ingredient,
        "form": form,
    }

    return render(
        request,
        "ingredients/ingredient_detail.html",
        context,
    )
