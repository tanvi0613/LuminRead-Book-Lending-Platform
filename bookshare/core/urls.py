# from django.contrib import admin
# from django.urls import path
# from . import views

# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('', views.home, name='index'),
#     path('login/', views.user_login, name='login'),
#     path('signup/', views.signup, name='signup'),
#     path('logout/', views.user_logout, name='logout'),
#     path('dashboard/', views.dashboard),
# ]



from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('lend/', views.lending, name='lend'),
    path('browse/', views.browse_books, name='browse_books'),
    path('borrow/<int:book_id>/', views.borrow_book, name='borrow_book'),
    path('return/<int:book_id>/', views.return_book, name='return_book'),
]
