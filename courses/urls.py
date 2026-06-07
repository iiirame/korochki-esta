from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('create-application/', views.create_application_view, name='create_application'),
    path('add-review/<int:application_id>/', views.add_review_view, name='add_review'),
    path('admin-panel/', views.admin_panel_view, name='admin_panel'),
]