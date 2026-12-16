from django.urls import path
from review import views
from review import review_api

urlpatterns = [
    path('food-review/', views.food_reviews, name='food_reviews'),
    path('add/<int:food_id>/', views.add_review, name='add_review'),
    path('edit/<int:review_id>/', views.edit_review, name='edit_review'),
    path('delete/<int:review_id>/', views.delete_review, name='delete_review'),
    path('admin-reviews/', views.admin_reviews, name='admin_reviews'),
    
    
    
    path('api/', review_api.ReviewListCreateView.as_view(), name='review_list_create'),
    path('api/<int:review_id>/', review_api.ReviewDetailView.as_view(), name='review_detail'),
]
