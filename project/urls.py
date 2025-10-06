from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from myapp import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.register, name='register'),
    path('home/', views.home, name='home'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('createblog/', views.createblog, name='createblog'),
    path('profile/<int:id>/', views.profile, name='profile'),
    
    # Blog details
    path('blogdetails/<int:id>/', views.blogdetails, name='blogdetails'),
    
    # Like functionality
    path('like/<int:id>/', views.like, name='like'),
    
    # Comment functionality
    path('comment/<int:id>/', views.comment, name='comment'),
    path('add_comment/<int:id>/', views.add_comment, name='add_comment'),
    path('delete_comment/<int:id>/', views.delete_comment, name='delete_comment'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)