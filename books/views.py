from django.views.generic import ListView, DetailView
from django.views.generic.edit import FormView
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db.models import Avg, Count
from .models import Book, Review
from .forms import ReviewForm


class BookListView(ListView):
    """Список книг"""
    model = Book
    template_name = 'books/book_list.html'
    context_object_name = 'books'
    paginate_by = 12

    def get_queryset(self):
        return Book.objects.filter(is_published=True).order_by('publication_date', 'created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        books = context['books']
        
        # Аннотируем книги рейтингом и количеством отзывов
        for book in books:
            # Получаем отзывы для книги
            reviews = book.reviews.filter(is_approved=True)
            avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
            reviews_count = reviews.count()
            book.avg_rating = avg_rating
            book.reviews_count = reviews_count
            
            # Генерируем звёзды для рейтинга
            if avg_rating:
                full_stars = int(avg_rating)
                half_star = avg_rating - full_stars >= 0.5
                empty_stars = 5 - full_stars - (1 if half_star else 0)
                stars = '★' * full_stars
                if half_star:
                    stars += '½'
                stars += '☆' * empty_stars
                book.rating_stars = stars
            else:
                book.rating_stars = '☆☆☆☆☆'
            
            # Подгружаем ссылки (не присваиваем, а сохраняем в атрибут для шаблона)
            book.active_links = book.links.filter(is_active=True)
        
        return context


class BookDetailView(DetailView):
    """Детальная страница книги"""
    model = Book
    template_name = 'books/book_detail.html'
    context_object_name = 'book'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        approved_reviews = self.object.reviews.filter(is_approved=True)
        context['reviews'] = approved_reviews
        context['links'] = self.object.links.filter(is_active=True)
        context['review_form'] = ReviewForm()
        
        # Рейтинг
        avg_rating = approved_reviews.aggregate(Avg('rating'))['rating__avg']
        context['avg_rating'] = avg_rating
        context['reviews_count'] = approved_reviews.count()
        
        # Звёзды для рейтинга
        if avg_rating:
            full_stars = int(avg_rating)
            half_star = avg_rating - full_stars >= 0.5
            empty_stars = 5 - full_stars - (1 if half_star else 0)
            stars = '★' * full_stars
            if half_star:
                stars += '½'
            stars += '☆' * empty_stars
            context['avg_rating_stars'] = stars
        else:
            context['avg_rating_stars'] = '☆☆☆☆☆'
        
        return context


class BookExcerptView(DetailView):
    """Страница отрывка книги"""
    model = Book
    template_name = 'books/book_excerpt.html'
    context_object_name = 'book'

    def get_queryset(self):
        return Book.objects.filter(is_published=True, excerpt__isnull=False).exclude(excerpt='')


class AddReviewView(LoginRequiredMixin, FormView):
    """Добавление отзыва о книге"""
    form_class = ReviewForm
    http_method_names = ['post']

    def form_valid(self, form):
        book = get_object_or_404(Book, slug=self.kwargs['slug'], is_published=True)
        review = form.save(commit=False)
        review.book = book
        review.user = self.request.user
        review.is_approved = False
        review.save()
        messages.success(self.request, 'Спасибо за отзыв! Он будет опубликован после проверки.')
        return redirect('books:book_detail', slug=book.slug)

    def form_invalid(self, form):
        book = get_object_or_404(Book, slug=self.kwargs['slug'])
        messages.error(self.request, 'Пожалуйста, исправьте ошибки в форме.')
        return redirect('books:book_detail', slug=book.slug)