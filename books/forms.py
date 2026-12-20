from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    """Форма для добавления отзыва"""

    class Meta:
        model = Review
        fields = ('text', 'rating')
        widgets = {
            'text': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Поделитесь своим мнением о книге...'
            }),
            'rating': forms.RadioSelect(choices=Review.RATING_CHOICES)
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['text'].label = 'Отзыв'
        self.fields['rating'].label = 'Оценка'
        self.fields['rating'].required = False
