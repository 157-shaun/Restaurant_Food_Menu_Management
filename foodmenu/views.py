from django.shortcuts import render


# Create your views here.
from django.shortcuts import render, redirect
from .models import Food, Category


def add_food(request):

    categories = Category.objects.all()

    if request.method == 'POST':
        name = request.POST['name']
        category_id = request.POST['category']
        price = request.POST['price']
        image = request.FILES['image']

        category = Category.objects.get(id=category_id)

        Food.objects.create(
            name=name,
            category=category,
            price=price,
            image=image,
        )

        return redirect('add_food')

    return render(request, 'addFood.html', {
        'categories': categories
    })

def food_list(request):
    foods=Food.objects.all()
    
    return render(request,"foodList.html",{"foods":foods})

def update_food(request,food_id):
    food=Food.objects.get(id=food_id)
    categories=Category.objects.all()
    
    if request.method=="POST":
        name=request.POST["name"]
        price=request.POST["price"]
        category_id=request.POST["category"]
        is_available = request.POST.get("is_available") == "on"
        
        if "image" in request.FILES:
            image=request.FILES["image"]
            food.image=image
        
        category=Category.objects.get(id=category_id)
        
        food.name=name
        food.price=price
        food.category=category
        food.is_available=is_available
        food.save()
        
        return redirect("food_list")
    return render(request,"updateFood.html",{"food":food,"categories":categories})

def delete_food(request, food_id):
    if request.method == "POST":
        food = Food.objects.get(id=food_id)
        food.delete()

    return redirect('food_list')
    
