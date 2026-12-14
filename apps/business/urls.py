from django.urls import path
from . import views
app_name='business'
urlpatterns=[path('projects/<int:pk>/assign/',views.assign,name='assign'),path('<str:key>/',views.listing,name='list'),path('<str:key>/create/',views.edit,name='create'),path('<str:key>/<int:pk>/edit/',views.edit,name='edit'),path('<str:key>/<int:pk>/delete/',views.delete,name='delete')]
