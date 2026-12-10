from django.shortcuts import render

# Create your views here.

from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.db import transaction


def signUp(request):
    if request.method == "POST":

        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]
        confirm_password = request.POST["confirm_password"]

        if User.objects.filter(username=username).exists():
            return HttpResponse("Username already exists")

        elif User.objects.filter(email=email).exists():
            return HttpResponse("Email already exists")

        elif password != confirm_password:
            return HttpResponse("Passwords do not match")

        else:
            with transaction.atomic():
                User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )

            return redirect("login")

    return render(request, "accounts/register.html")
