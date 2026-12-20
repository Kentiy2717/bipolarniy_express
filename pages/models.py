from django.db import models
from django.urls import reverse


class Page(models.Model):
    """Статическая страница"""

    title = models.CharField(
        max_length=200,
        verbose_name='Заголовок'
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name='URL'
    )
    content = models.TextField(
        verbose_name='Содержание'
    )
    is_published = models.BooleanField(
        default=True,
        verbose_name='Опубликовано'
    )
    show_in_menu = models.BooleanField(
        default=False,
        verbose_name='Показывать в меню'
    )
    menu_order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Порядок в меню'
    )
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
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Создано'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Обновлено'
    )

    class Meta:
        verbose_name = 'Страница'
        verbose_name_plural = 'Страницы'
        ordering = ['menu_order', 'title']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('pages:page_detail', args=[self.slug])

    @property
    def seo_title(self):
        return self.meta_title or self.title
