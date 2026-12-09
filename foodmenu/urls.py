from django.urls import path
from foodmenu import views

urlpatterns = [
    path("add-food/",views.add_food,name="add_food"),
    path("food-list/",views.food_list,name="food_list")
]
