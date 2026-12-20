from django.views.generic import DetailView
from .models import Page
from users.models import MyUser


class PageDetailView(DetailView):
    model = Page
    template_name = 'pages/page_detail.html'
    context_object_name = 'page'

    def get_queryset(self):
        return Page.objects.filter(is_published=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            author = MyUser.objects.get(username='Poputchik')
            context['author_user'] = author
        except MyUser.DoesNotExist:
            context['author_user'] = None
        return context
