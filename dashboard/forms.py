from django import forms
from .models import UploadedDataset


class CSVUploadForm(forms.ModelForm):
    class Meta:
        model  = UploadedDataset
        fields = ['name', 'file']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Q4 2024 Sales Data',
            }),
            'file': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': '.csv',
            }),
        }
        labels = {
            'name': 'Dataset Name',
            'file': 'CSV File',
        }

    def clean_file(self):
        f = self.cleaned_data.get('file')
        if f:
            if not f.name.endswith('.csv'):
                raise forms.ValidationError('Only .csv files are allowed.')
            if f.size > 10 * 1024 * 1024:
                raise forms.ValidationError('File size must be under 10 MB.')
        return f


class AskAIForm(forms.Form):
    question = forms.CharField(
        max_length=500,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'e.g. Which product generated the most revenue? What was the best month?',
            'autocomplete': 'off',
        }),
        label='',
    )
