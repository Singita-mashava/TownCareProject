from django.urls import path
from . import views

urlpatterns = [
    path('', views.noticeboard, name='noticeboard'),
    path('<int:notice_id>/', views.notice_detail, name='notice_detail'),
]