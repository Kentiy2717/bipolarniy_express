from django.urls import path
from . import views

app_name = 'pages'

urlpatterns = [
    path('about/', views.PageDetailView.as_view(), {'slug': 'about'}, name='about'),
    path('contacts/', views.PageDetailView.as_view(), {'slug': 'contacts'}, name='contacts'),
    path('privacy/', views.PageDetailView.as_view(), {'slug': 'privacy'}, name='privacy'),
    path('<slug:slug>/', views.PageDetailView.as_view(), name='page_detail'),
]
