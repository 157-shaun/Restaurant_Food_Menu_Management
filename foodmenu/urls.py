from django.urls import path
from foodmenu import views
from foodmenu import food_api

urlpatterns = [
    path("",views.home,name="index"),
    path("add-food/",views.add_food,name="add_food"),
    path("food-list/",views.food_list,name="food_list"),
    path("update-food/<int:food_id>/",views.update_food,name="update_food"),
    path('delete-food/<int:food_id>/', views.delete_food, name='delete_food'),
    path("food-detail/<int:food_id>/",views.food_detail,name="food_detail"),
    
    
    path('api_categorylist/', food_api.category_list_api, name='category_list_api'),
    path('api_foodlist/', food_api.food_list_api, name='food_list_api'),
    path('api_fooddetail/<int:food_id>/', food_api.food_detail_api, name='food_detail_api'),
    path('api_addfood/', food_api.add_food_api, name='add_food_api'),
    path('api_updatefood/<int:food_id>/',food_api.update_food_api,name='update_food_partial_api'),
    path('api_deletefood/<int:food_id>/',food_api.delete_food_api,name='delete_food_api'),
]
