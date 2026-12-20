from django.views.generic import TemplateView
from books.models import Book
from users.models import MyUser


class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # последняя книга
        latest_book = Book.objects.filter(is_published=True).order_by('-publication_date', '-created_at').first()
        context['books'] = latest_book

        # автор (пользователь с ником Poputchik)
        author_user = MyUser.objects.filter(username='Poputchik').first()
        context['author_user'] = author_user

        return context
