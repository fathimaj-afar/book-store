"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from bookapp import views
urlpatterns = [
    path("admin/", admin.site.urls),
    path('', views.home, name='home'),
    path('register/', views.User_register, name='register'),
    path('login/', views.login, name='login'),
    path('book_add/', views.book_add, name='book_add'),
    path('book_detail/<int:id>/', views.book_detail, name='book_detail'),
    path('userprofile/', views.userprofile, name='userprofile'),
    path('update_book/<int:id>/', views.update_book, name='update_book'),
    path('delete_book/<int:id>/', views.delete_book, name='delete_book'),
    path('book_status/<int:id>/', views.book_status, name='book_status'),
    path('add_to_cart/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('view_cart/', views.view_cart, name='view_cart'),
    path('my_purchases/', views.my_purchases, name='my_purchases'),
    path('add_rating/<int:id>/', views.add_rating, name='add_rating'),
    path('view_ratings/<int:id>/', views.view_ratings, name='view_ratings'),
    path('report/<int:id>/', views.reporting, name='report'),
    path('logout/', views.logout, name='logout'),
    path('download_book/<int:id>/',views.download_book,name='download_book'),
    path('read_book/<int:id>/',views.read_book,name='read_book'),
    path('purchase_success/<int:id>/',views.purchase_success,name='purchase_success'),
    path('remove_from_cart/<int:id>/', views.remove_from_cart, name='remove_from_cart'),
    path('purchase/<int:id>/', views.purchase_function, name='purchase'),
    path('change_user_status/<int:id>/', views.change_user_status, name='change_user_status'),

    path('remove_user/<int:id>/', views.remove_user, name='remove_user'),

    path('unblock_book/<int:id>/', views.unblock_book, name='unblock_book'),        
    path('block_book/<int:id>/', views.block_book, name='block_book'),
    path('remove_book/<int:id>/', views.remove_book, name='remove_book'),       
    path('booknest-admin/',views.admin_dashboard,name='admin_dashboard'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('read_book/<int:id>/', views.read_book, name='read_book'),
    path('download_book/<int:id>/', views.download_book, name='download_book'),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    
    
    
    
    
    
    
    
