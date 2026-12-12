from django.urls import path
from review import views

urlpatterns = [
    path('food-review/', views.food_reviews, name='food_reviews'),
    path('add/<int:food_id>/', views.add_review, name='add_review'),
    path('edit/<int:review_id>/', views.edit_review, name='edit_review'),
    path('delete/<int:review_id>/', views.delete_review, name='delete_review'),
    path('admin-reviews/', views.admin_reviews, name='admin_reviews'),
]
