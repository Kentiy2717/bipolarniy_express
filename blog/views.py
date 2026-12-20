from django.db.models import Count, Q
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import ListView, DetailView
from django.views.generic.edit import FormView
from django.utils import timezone

from .forms import PostCommentForm
from .models import Post, Category, Tag


class PostListView(ListView):
    """Список опубликованных постов"""

    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        queryset = Post.objects.filter(
            status='published',
            publish_at__lte=timezone.now()
        ).select_related('author', 'category').prefetch_related('tags').annotate(
            comments_count=Count('comments', filter=Q(comments__is_approved=True))
        ).order_by('-publish_at')

        # Фильтрация по категориям
        categories = self.request.GET.get('category')
        if categories:
            category_list = categories.split(',')
            queryset = queryset.filter(category__slug__in=category_list)

        # Фильтрация по тегам
        tags = self.request.GET.get('tag')
        if tags:
            tag_list = tags.split(',')
            queryset = queryset.filter(tags__slug__in=tag_list)

        # Фильтрация по авторам
        authors = self.request.GET.get('author')
        if authors:
            author_list = authors.split(',')
            queryset = queryset.filter(author__id__in=author_list)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.filter(posts__isnull=False).distinct()
        context['tags'] = Tag.objects.filter(posts__isnull=False).distinct()
        context['authors'] = Post.objects.filter(
            status='published',
            publish_at__lte=timezone.now()
        ).select_related('author').values_list('author', flat=True).distinct()
        # Получаем объекты авторов
        from django.contrib.auth import get_user_model
        User = get_user_model()
        author_ids = context['authors']
        context['authors'] = User.objects.filter(id__in=author_ids)
        return context


class PostFilterView(ListView):
    """AJAX-фильтрация постов"""

    model = Post
    template_name = 'blog/partials/posts_list.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        queryset = Post.objects.filter(
            status='published',
            publish_at__lte=timezone.now()
        ).select_related('author', 'category').prefetch_related('tags').annotate(
            comments_count=Count('comments', filter=Q(comments__is_approved=True))
        ).order_by('-publish_at')

        categories = self.request.GET.get('category')
        if categories:
            category_list = categories.split(',')
            queryset = queryset.filter(category__slug__in=category_list)

        tags = self.request.GET.get('tag')
        if tags:
            tag_list = tags.split(',')
            queryset = queryset.filter(tags__slug__in=tag_list)

        authors = self.request.GET.get('author')
        if authors:
            author_list = authors.split(',')
            queryset = queryset.filter(author__id__in=author_list)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Добавляем page_obj в контекст для пагинации
        return context

    def clean(self):
        if self.tags.count() > 7:
            raise ValidationError('У поста не может быть больше 7 тегов.')

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class PostDetailView(DetailView):
    """Детальная страница поста"""

    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'

    def get_queryset(self):
        return Post.objects.filter(
            status='published',
            publish_at__lte=timezone.now()
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = PostCommentForm()
        context['comments'] = self.object.comments.filter(
            is_approved=True,
            parent__isnull=True
        ).select_related('user')
        return context

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        post = self.get_object()
        session_key = request.session.session_key
        if not session_key:
            request.session.save()
            session_key = request.session.session_key

        from .models import PostView
        PostView.objects.get_or_create(
            post=post,
            ip_address=request.META.get('REMOTE_ADDR'),
            session_key=session_key
        )
        return response


class CategoryDetailView(ListView):
    """Посты в категории"""

    model = Post
    template_name = 'blog/category_detail.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'])
        return Post.objects.filter(
            category=self.category,
            status='published',
            publish_at__lte=timezone.now()
        ).select_related('author').order_by('-publish_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        context['categories'] = Category.objects.filter(posts__isnull=False).distinct()
        context['tags'] = Tag.objects.filter(posts__isnull=False).distinct()
        return context


class TagDetailView(ListView):
    """Посты с тегом"""

    model = Post
    template_name = 'blog/tag_detail.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        self.tag = get_object_or_404(Tag, slug=self.kwargs['slug'])
        return Post.objects.filter(
            tags=self.tag,
            status='published',
            publish_at__lte=timezone.now()
        ).select_related('author').order_by('-publish_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tag'] = self.tag
        context['categories'] = Category.objects.filter(posts__isnull=False).distinct()
        context['tags'] = Tag.objects.filter(posts__isnull=False).distinct()
        return context


class AddCommentView(LoginRequiredMixin, FormView):
    """Добавление комментария к посту"""

    form_class = PostCommentForm
    http_method_names = ['post']

    def form_valid(self, form):
        post = get_object_or_404(Post, slug=self.kwargs['slug'])
        comment = form.save(commit=False)
        comment.post = post
        comment.user = self.request.user
        comment.is_approved = False
        comment.save()
        messages.success(self.request, 'Спасибо за комментарий! Он появится после проверки.')
        return redirect('blog:post_detail', slug=post.slug)

    def form_invalid(self, form):
        post = get_object_or_404(Post, slug=self.kwargs['slug'])
        messages.error(self.request, 'Пожалуйста, исправьте ошибки в форме.')
        return redirect('blog:post_detail', slug=post.slug)
