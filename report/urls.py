from django.urls import path
from . import views

urlpatterns = [
    path('', views.report_issue, name='report_issue'),
    path('confirmation/<str:reference_number>/', views.confirmation, name='confirmation'),
    path('issue/<str:reference_number>/', views.issue_detail, name='issue_detail'),
    path('save-voice/', views.save_voice_recording, name='save_voice_recording'),
]