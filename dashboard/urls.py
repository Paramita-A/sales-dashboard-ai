from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('register/', views.register_view,  name='register'),
    path('login/',    views.login_view,     name='login'),
    path('logout/',   views.logout_view,    name='logout'),

    # Main
    path('',                            views.home,           name='home'),
    path('upload/',                     views.upload_csv,     name='upload'),
    path('dashboard/<int:pk>/',         views.dashboard_view, name='dashboard_view'),
    path('dashboard/<int:pk>/ask/',     views.ask_ai,         name='ask_ai'),
    path('dashboard/<int:pk>/delete/',  views.delete_dataset, name='delete_dataset'),
]
