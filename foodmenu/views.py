from django.shortcuts import render,get_object_or_404
from accounts.decorators import superuser_required
from accounts.decorators import login_required


# Create your views here.
from django.shortcuts import render, redirect
from .models import Food, Category

def home(request):
    return render(request,"index.html")

@superuser_required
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


@login_required(login_url='login')
def food_list(request):
    foods = Food.objects.all()
    categories = Category.objects.all()

    # Search filter
    search_query = request.GET.get('q', '')

    if search_query:
        foods = foods.filter(name__icontains=search_query)

    # Category filter
    category = request.GET.get('category')

    if category:
        foods = foods.filter(category_id=category)

    # Price filter
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if min_price:
        foods = foods.filter(price__gte=min_price)

    if max_price:
        foods = foods.filter(price__lte=max_price)

    # Availability filter
    availability = request.GET.get('availability')

    if availability == 'available':
        foods = foods.filter(is_available=True)

    elif availability == 'unavailable':
        foods = foods.filter(is_available=False)

    return render(request, "foodList.html", {
        "foods": foods,
        "categories": categories,
        "search_query": search_query,
        "selected_category": category or '',
        "min_price": min_price or '',
        "max_price": max_price or '',
        "availability": availability or '',
    })

@superuser_required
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

@superuser_required
def delete_food(request, food_id):
    if request.method == "POST":
        food = Food.objects.get(id=food_id)

        if food.image:
            food.image.delete(save=False)

        food.delete()

    return redirect("food_list")

@login_required(login_url="login")
def food_detail(request,food_id):
    food = Food.objects.get(id=food_id)

    return render(request, 'foodDetails.html', {
        'food': food
    })



  
