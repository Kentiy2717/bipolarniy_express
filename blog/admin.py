from django.contrib import admin
from django.utils import timezone
from .models import Category, Tag, Post, PostView, PostComment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


class PostCommentInline(admin.TabularInline):
    model = PostComment
    extra = 0
    fields = ('user', 'text', 'is_approved', 'created_at')
    readonly_fields = ('created_at',)


class PostViewInline(admin.TabularInline):
    model = PostView
    extra = 0
    fields = ('ip_address', 'viewed_at')
    readonly_fields = ('viewed_at',)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'is_published_display', 'publish_at', 'category', 'author')
    list_filter = ('status', 'category', 'tags', 'publish_at')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'slug', 'author', 'category', 'tags', 'content', 'excerpt', 'featured_image')
        }),
        ('Публикация', {
            'fields': ('status', 'publish_at'),
            'description': 'Если статус "Опубликовано", но дата публикации в будущем — пост будет скрыт до этого времени.'
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
    )
    inlines = [PostCommentInline, PostViewInline]
    date_hierarchy = 'publish_at'
    actions = ['publish_now', 'set_as_draft']

    def is_published_display(self, obj):
        return obj.is_published
    is_published_display.boolean = True
    is_published_display.short_description = 'Опубликован (с учётом времени)'

    def publish_now(self, request, queryset):
        updated = queryset.update(status='published', publish_at=timezone.now())
        self.message_user(request, f'Опубликовано {updated} постов.')
    publish_now.short_description = 'Опубликовать выбранные посты сейчас'

    def set_as_draft(self, request, queryset):
        updated = queryset.update(status='draft')
        self.message_user(request, f'Переведено в черновики {updated} постов.')
    set_as_draft.short_description = 'Перевести в черновики'


@admin.register(PostComment)
class PostCommentAdmin(admin.ModelAdmin):
    list_display = ('post', 'author_display', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('post__title', 'user__username', 'text')
    actions = ['approve_comments', 'reject_comments']

    def approve_comments(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'Одобрено {updated} комментариев.')
    approve_comments.short_description = 'Одобрить выбранные комментарии'

    def reject_comments(self, request, queryset):
        updated = queryset.update(is_approved=False)
        self.message_user(request, f'Отклонено {updated} комментариев.')
    reject_comments.short_description = 'Отклонить выбранные комментарии'

    def author_display(self, obj):
        return obj.author_display
    author_display.short_description = 'Автор'
    author_display.admin_order_field = 'user__username'
