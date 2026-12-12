from django.shortcuts import render
from review.decorators import superuser_required
from django.core.exceptions import PermissionDenied

# Create your views here.

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from foodmenu.models import Food
from review.models import Review


# Display all foods for users
@login_required(login_url='login')
def food_reviews(request):

    if request.user.is_superuser:
        return redirect('admin_reviews')

    foods = Food.objects.all()

    for food in foods:
        food.user_review = Review.objects.filter(
            user=request.user,
            food=food
        ).first()

    return render(request, 'foodReviews.html', {
        'foods': foods
    })


# Add a review
@login_required(login_url='login')
def add_review(request, food_id):

    if request.user.is_superuser:
        return redirect('admin_reviews')

    food = get_object_or_404(Food, id=food_id)

    existing_review = Review.objects.filter(
        user=request.user,
        food=food
    ).first()

    if existing_review:
        return redirect('edit_review', review_id=existing_review.id)

    if request.method == 'POST':
        description = request.POST.get('description', '').strip()

        if description:
            Review.objects.create(
                user=request.user,
                food=food,
                description=description
            )

            return redirect('food_reviews')

    return render(request, 'addReview.html', {
        'food': food
    })


# Edit your own review
@login_required(login_url='login')
def edit_review(request, review_id):

    if request.user.is_superuser:
        return redirect('admin_reviews')

    review = get_object_or_404(
        Review,
        id=review_id,
        user=request.user
    )

    if request.method == 'POST':
        description = request.POST.get('description', '').strip()

        if description:
            review.description = description
            review.save()

            return redirect('food_reviews')

    return render(request, 'editReview.html', {
        'review': review
    })


# Delete your own review

@login_required(login_url='login')
def delete_review(request, review_id):

    review = get_object_or_404(
        Review,
        id=review_id
    )

    # Admin can delete any review
    if request.user.is_superuser:
        if request.method == 'POST':
            review.delete()

        return redirect('admin_reviews')

    # Normal users can delete only their own reviews
    if review.user != request.user:
        raise PermissionDenied

    if request.method == 'POST':
        review.delete()

    return redirect('food_reviews')



# Admin can view all reviews
@superuser_required
def admin_reviews(request):

    reviews = Review.objects.select_related(
        'user',
        'food'
    ).order_by('-created_at')

    return render(request, 'adminReviews.html', {
        'reviews': reviews
    })