"""
URL configuration for library project.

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
from app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.index,name='index'),
    path('register/',views.register_view,name='register'),
    path('login/',views.login_view,name='login'),
    path('home/',views.home_view,name='home'),
    path('user_books/',views.user_books,name='user_books'),
    path('my_requests/',views.my_requests,name='my_requests'),
    path('my_books',views.my_books,name='my_books'),
    path('user/notifications/',views.my_notifications,name='my_notifications'),
    path('logout',views.user_logout,name='logout'),
    path('admin_dashboard/',views.admin_dashboard,name='admin_dashboard'),
    path('manage_books/',views.manage_books,name='manage_books'),
    path('add_book/',views.add_book,name='add_book'),
    path('edit_book/<int:id>/',views.edit_book,name='edit_book'),
    path('delete_book/<int:id>/',views.delete_book,name='delete_book'),
    path('manage_users/',views.manage_users,name='manage_users'),
    path('manage_requests/',views.manage_requests,name='manage_requests'),
    path('approve_request/<int:id>/',views.approve_request,name="approve_request"),
    path('reject_request/<int:id>/',views.reject_request,name="reject_request"),
    path('send_notification/',views.send_notification,name='send_notification'),
    path('request_book/<int:book_id>/', views.request_book, name='request_book'),
    path('my_borrowed_books/',views.my_borrowed_books,name='my_borrowed_books'),
    path('borrow/<int:book_id>/',views.borrow_book,name='borrow_book'),
    path('return/<int:transaction_id>/',views.return_book,name='return_book'),


    
]
