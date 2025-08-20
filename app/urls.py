# myproject/urls.py
from django.contrib import admin
from django.urls import path
from app import views 
from django.shortcuts import redirect 

urlpatterns = [
    path('', lambda request: redirect('login')),
    path('admin/', admin.site.urls),
    path('login/', views.login_view, name='login'),  # Changed from '' to 'login/'
    path('register/', views.register_view, name='register'),
    path('home/', views.home_view, name='home'),

    path('chat/', views.chat_view, name='chat'),
]