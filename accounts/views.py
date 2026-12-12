from django.shortcuts import render
from django.contrib.auth.decorators import login_required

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

    return render(request, "register.html")


from django.shortcuts import render, redirect
from django.contrib import auth


def signIn(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = auth.authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            auth.login(request, user)

            if user.is_superuser:
                return redirect("index")  # Admin
            else:
                return redirect("index")  # Normal user

        return render(request, "signIn.html", {
            "error": "Invalid username or password"
        })

    return render(request, "signIn.html")

@login_required(login_url="login")
def logout(request):
    if request.method == "POST":
        auth.logout(request)

    return redirect("/")



