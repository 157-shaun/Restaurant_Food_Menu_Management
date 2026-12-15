from django.urls import path,include
from foodmenu import views
from foodmenu import food_api
from rest_framework.routers import DefaultRouter

# Router creation
router = DefaultRouter()

# Register ViewSets
router.register("foods", food_api.FoodViewSet, basename="foods")
router.register("categories", food_api.CategoryViewSet, basename="categories")

urlpatterns = [
    path("",views.home,name="index"),
    path("add-food/",views.add_food,name="add_food"),
    path("food-list/",views.food_list,name="food_list"),
    path("update-food/<int:food_id>/",views.update_food,name="update_food"),
    path('delete-food/<int:food_id>/', views.delete_food, name='delete_food'),
    path("food-detail/<int:food_id>/",views.food_detail,name="food_detail"),
    
    path("api/", include(router.urls)),
]

