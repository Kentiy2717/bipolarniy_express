from pages.models import Page


def menu_pages(request):
    """Передаёт в шаблон страницы для меню"""

    return {
        'menu_pages': Page.objects.filter(
            is_published=True,
            show_in_menu=True
        ).order_by('menu_order')
    }
