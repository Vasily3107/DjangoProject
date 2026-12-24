from django.contrib import admin
from django.urls import path

from main import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('log_out/', views.log_out, name='log_out'),
    path('profile/', views.profile, name='profile'),

    path('tournaments/', views.tournaments, name='tournaments'),
    path('tournaments/create', views.add_tournament, name='add_tournament'),
    path('tournaments/edit/<int:id>', views.edit_tournament, name='edit_tournament'),
    path('tournaments/delete/<int:id>', views.del_tournament, name='delete_tournament'),
    path('tournaments/register/<int:id>', views.reg_tournament, name='reg_tournament'),
    path('tournaments/register/cancel/<int:id>', views.cancel_reg_tournament, name='cancel_reg'),


]