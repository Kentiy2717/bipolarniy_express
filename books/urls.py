from django.urls import path
from . import views

app_name = 'books'

urlpatterns = [
    path('', views.BookListView.as_view(), name='book_list'),
    path('<slug:slug>/', views.BookDetailView.as_view(), name='book_detail'),
    path('<slug:slug>/excerpt/', views.BookExcerptView.as_view(), name='book_excerpt'),
    path('<slug:slug>/review/', views.AddReviewView.as_view(), name='add_review'),
]
