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