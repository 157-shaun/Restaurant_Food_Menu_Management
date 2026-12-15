from rest_framework.decorators import api_view
from rest_framework.response import Response
from foodmenu.models import Food,Category
from foodmenu.serializers import FoodSerializer,CategorySerializer
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import BasePermission, SAFE_METHODS
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied


from rest_framework import viewsets
from foodmenu.models import Food, Category
from foodmenu.serializers import FoodSerializer, CategorySerializer



class IsAdminOrReadOnly(BasePermission):

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_superuser
        )

class FoodViewSet(viewsets.ModelViewSet):
    queryset = Food.objects.all()
    serializer_class = FoodSerializer
    permission_classes = [IsAdminOrReadOnly]

    @action(
        detail=True,
        methods=['get'],
        permission_classes=[IsAuthenticated],
        url_path='detail'
    )
    def food_detail(self, request, pk=None):

        if request.user.is_superuser:
            raise PermissionDenied("Admins cannot access food details.")

        food = self.get_object()
        serializer = self.get_serializer(food)

        return Response(serializer.data)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]