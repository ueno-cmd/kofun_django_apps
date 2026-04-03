from django.urls import path
from . import views

urlpatterns = [
    path('', views.MapView.as_view(), name='map'),
    path('api/kofun/', views.KofunListAPIView.as_view(), name='kofun-list'),
    path('api/chat/', views.ChatAPIView.as_view(), name='chat'),
]
