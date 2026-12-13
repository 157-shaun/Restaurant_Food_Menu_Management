from rest_framework.decorators import api_view
from rest_framework.response import Response
from foodmenu.models import Food,Category
from foodmenu.serializers import FoodSerializer,CategorySerializer
from django.shortcuts import get_object_or_404
from rest_framework import status


@api_view(['GET'])
def category_list_api(request):
    categories = Category.objects.all()
    serializer = CategorySerializer(categories, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def food_list_api(request):
    foods = Food.objects.all()
    serializer = FoodSerializer(foods, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def food_detail_api(request, food_id):
    food = get_object_or_404(Food, id=food_id)
    serializer = FoodSerializer(food)
    return Response(serializer.data)

@api_view(['POST'])
def add_food_api(request):
    serializer = FoodSerializer(data=request.data)
   
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)

    return Response(serializer.errors, status=400)

@api_view(['PATCH'])
def update_food_api(request, food_id):
    food = get_object_or_404(Food, id=food_id)

    serializer = FoodSerializer(
        food,
        data=request.data,
        partial=True
    )

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)

    return Response(serializer.errors, status=400)

@api_view(['DELETE'])
def delete_food_api(request, food_id):
    food = get_object_or_404(Food, id=food_id)

    food.delete()

    return Response(
        {"message": "Food deleted successfully"},
        status=200
    )