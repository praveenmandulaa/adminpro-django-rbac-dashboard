from django.urls import path
from . import views
app_name='notifications'
urlpatterns=[path('',views.index,name='index'),path('feed/',views.feed,name='feed'),path('<int:pk>/state/',views.state,name='state'),path('read-all/',views.all_read,name='all_read')]
