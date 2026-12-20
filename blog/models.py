from django.db import models
from django.conf import settings
from django.urls import reverse
from django.utils import timezone


class Category(models.Model):
    """Категория поста"""

    name = models.CharField(
        max_length=100,
        verbose_name='Название'
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        verbose_name='URL'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Описание'
    )

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('blog:category_detail', args=[self.slug])


class Tag(models.Model):
    """Тег поста"""

    name = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Название'
    )
    slug = models.SlugField(
        max_length=50,
        unique=True,
        verbose_name='URL'
    )

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('blog:tag_detail', args=[self.slug])


class Post(models.Model):
    """Пост в блоге"""

    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('published', 'Опубликовано'),
    ]

    title = models.CharField(
        max_length=200,
        verbose_name='Заголовок'
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name='URL'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='blog_posts',
        verbose_name='Автор'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='posts',
        verbose_name='Категория'
    )
    tags = models.ManyToManyField(
        Tag,
        blank=True,
        related_name='posts',
        verbose_name='Теги'
    )
    content = models.TextField(
        verbose_name='Содержание'
    )
    excerpt = models.TextField(
        blank=True,
        verbose_name='Анонс',
        help_text='Краткое описание для списка постов. Если не указано, генерируется автоматически.'
    )
    featured_image = models.ImageField(
        upload_to='blog/',
        blank=True,
        null=True,
        verbose_name='Главное изображение'
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name='Статус'
    )
    publish_at = models.DateTimeField(
        default=timezone.now,
        verbose_name='Дата и время публикации',
        help_text=(
            'Пост будет опубликован в указанную дату и время. Если статус "Опубликовано",'
            ' но дата в будущем — пост будет скрыт до этого времени.'
        )
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Создано'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Обновлено'
    )
    # SEO поля
    meta_title = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='SEO заголовок'
    )
    meta_description = models.CharField(
        max_length=500,
        blank=True,
        verbose_name='SEO описание'
    )
    meta_keywords = models.CharField(
        max_length=500,
        blank=True,
        verbose_name='SEO ключевые слова'
    )

    class Meta:
        verbose_name = 'Пост'
        verbose_name_plural = 'Посты'
        ordering = ['-publish_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog:post_detail', args=[self.slug])

    @property
    def is_published(self):
        """Проверка, опубликован ли пост (с учётом отложенной публикации)"""

        return self.status == 'published' and self.publish_at <= timezone.now()

    @property
    def seo_title(self):
        return self.meta_title or self.title

    @property
    def seo_description(self):
        return self.meta_description or self.excerpt[:160] if self.excerpt else self.content[:160]

    def get_excerpt(self):
        """Возвращает анонс или автоматическую вырезку из контента"""

        if self.excerpt:
            return self.excerpt
        # Удаляем HTML-теги и обрезаем
        import re
        text = re.sub(r'<[^>]+>', '', self.content)
        return text[:200] + '...' if len(text) > 200 else text

    def save(self, *args, **kwargs):
        # Автоматическая генерация slug, если не указан
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class PostView(models.Model):
    """Просмотры постов (для статистики)"""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='views',
        verbose_name='Пост'
    )
    ip_address = models.GenericIPAddressField(
        verbose_name='IP адрес'
    )
    session_key = models.CharField(
        max_length=40,
        blank=True,
        verbose_name='Ключ сессии'
    )
    viewed_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Время просмотра'
    )

    class Meta:
        verbose_name = 'Просмотр'
        verbose_name_plural = 'Просмотры'
        unique_together = ['post', 'ip_address', 'session_key']


class PostComment(models.Model):
    """Комментарии к постам"""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Пост'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='blog_comments',
        verbose_name='Пользователь'
    )
    text = models.TextField(
        verbose_name='Текст комментария'
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies',
        verbose_name='Ответ на'
    )
    is_approved = models.BooleanField(
        default=False,
        verbose_name='Одобрено'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Создано'
    )

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ['created_at']

    def __str__(self):
        name = self.user.username if self.user else 'Аноним'
        return f'{name} — {self.post.title}'

    @property
    def author_display(self):
        if self.user:
            return self.user.get_full_name() or self.user.username
        return 'Аноним'
