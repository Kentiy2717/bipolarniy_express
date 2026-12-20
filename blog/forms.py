from django import forms
from .models import PostComment


class PostCommentForm(forms.ModelForm):
    """Форма для добавления комментария к посту"""

    class Meta:
        model = PostComment
        fields = ('text',)
        widgets = {
            'text': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Напишите комментарий...'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['text'].label = ''
