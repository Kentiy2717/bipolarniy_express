from django.contrib import admin
from .models import Book, BookLink, Review


class BookLinkInline(admin.TabularInline):
    model = BookLink
    extra = 1
    fields = ('link_type', 'url', 'price', 'is_active')


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    fields = ('user', 'text', 'rating', 'is_approved')
    readonly_fields = ('created_at',)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'series_number', 'publication_date', 'is_published', 'is_coming_soon')
    list_filter = ('is_published', 'is_coming_soon', 'series', 'publication_date')
    search_fields = ('title', 'subtitle', 'description')
    prepopulated_fields = {'slug': ('title',)}
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'slug', 'subtitle', 'description', 'excerpt', 'cover')
        }),
        ('Выходные данные', {
            'fields': ('publication_date', 'is_published', 'is_coming_soon')
        }),
        ('Серия', {
            'fields': ('series', 'series_number')
        }),
    )
    inlines = [BookLinkInline, ReviewInline]


@admin.register(BookLink)
class BookLinkAdmin(admin.ModelAdmin):
    list_display = ('book', 'link_type', 'url', 'price', 'is_active')
    list_filter = ('link_type', 'is_active')
    search_fields = ('book__title', 'url')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('book', 'author_display', 'rating', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'rating', 'created_at')
    search_fields = ('book__title', 'user__username', 'text')
    actions = ['approve_reviews', 'reject_reviews']

    def approve_reviews(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'Одобрено {updated} отзывов.')
    approve_reviews.short_description = 'Одобрить выбранные отзывы'

    def reject_reviews(self, request, queryset):
        updated = queryset.update(is_approved=False)
        self.message_user(request, f'Отклонено {updated} отзывов.')
    reject_reviews.short_description = 'Отклонить выбранные отзывы'

    def author_display(self, obj):
        return obj.author_display
    author_display.short_description = 'Автор'
    author_display.admin_order_field = 'user__username'
