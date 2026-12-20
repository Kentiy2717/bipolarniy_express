from django.db import models
from django.urls import reverse

from config import settings


class Book(models.Model):
    """Модель книги"""

    title = models.CharField(
        max_length=200,
        verbose_name='Название'
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name='URL'
    )
    subtitle = models.CharField(
        max_length=300,
        blank=True,
        verbose_name='Подзаголовок'
    )
    description = models.TextField(
        verbose_name='Аннотация'
    )
    excerpt = models.TextField(
        blank=True,
        verbose_name='Отрывок'
    )
    cover = models.ImageField(
        upload_to='books/covers/',
        blank=True,
        null=True,
        verbose_name='Обложка'
    )
    publication_date = models.DateField(
        blank=True,
        null=True,
        verbose_name='Дата выхода'
    )
    is_published = models.BooleanField(
        default=True,
        verbose_name='Опубликовано'
    )
    is_coming_soon = models.BooleanField(
        default=False,
        verbose_name='Скоро выходит'
    )
    series = models.CharField(
        max_length=100,
        default='Биполярный экспресс',
        verbose_name='Серия'
    )
    series_number = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        verbose_name='Номер в серии'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Создано'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Обновлено'
    )

    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'
        ordering = ['-publication_date', '-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('books:book_detail', args=[self.slug])


class BookLink(models.Model):
    """Ссылки на покупку книги"""

    LINK_TYPES = [
        ('litres', 'Литрес'),
        ('ozon', 'Ozon'),
        ('wildberries', 'Wildberries'),
        ('ridero', 'Ridero'),
        ('bookmate', 'Bookmate'),
        ('yandex_books', 'Яндекс Книги'),
        ('other', 'Другое'),
    ]

    book = models.ForeignKey(
        to=Book,
        on_delete=models.CASCADE,
        related_name='links',
        verbose_name='Книга'
    )
    link_type = models.CharField(
        max_length=20,
        choices=LINK_TYPES,
        verbose_name='Тип площадки'
    )
    url = models.URLField(
        verbose_name='Ссылка'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активна'
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='Цена'
    )

    class Meta:
        verbose_name = 'Ссылка на книгу'
        verbose_name_plural = 'Ссылки на книги'
        ordering = ['book', 'link_type']

    def __str__(self):
        return f'{self.book.title} — {self.get_link_type_display()}'


class Review(models.Model):
    """Отзывы на книгу"""

    RATING_CHOICES = [
        (1, '★'),
        (2, '★★'),
        (3, '★★★'),
        (4, '★★★★'),
        (5, '★★★★★'),
    ]

    book = models.ForeignKey(
        to=Book,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Книга'
    )
    user = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='book_reviews',
        verbose_name='Пользователь'
    )
    text = models.TextField(
        verbose_name='Текст отзыва'
    )
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
        blank=True,
        null=True,
        verbose_name='Оценка'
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
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']

    def __str__(self):
        if self.user:
            return f'{self.book.title} — {self.user.username}'
        return f'{self.book.title} — Аноним'

    @property
    def author_display(self):
        """Отображаемое имя автора отзыва"""

        if self.user:
            return self.user.get_full_name() or self.user.username
        return 'Аноним'

    @property
    def rating_stars(self):
        """Возвращает строку звёзд для отображения"""

        if not self.rating:
            return ''
        return '★' * self.rating + '☆' * (5 - self.rating)
