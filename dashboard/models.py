from django.db import models
from django.contrib.auth.models import User


class UploadedDataset(models.Model):
    user        = models.ForeignKey(User, on_delete=models.CASCADE, related_name='datasets')
    name        = models.CharField(max_length=200)
    file        = models.FileField(upload_to='uploads/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    row_count   = models.IntegerField(default=0)
    col_count   = models.IntegerField(default=0)
    columns     = models.TextField(default='')   # comma-separated column names
    file_size   = models.IntegerField(default=0) # bytes

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.name

    @property
    def columns_list(self):
        return [c.strip() for c in self.columns.split(',') if c.strip()]

    @property
    def file_size_kb(self):
        return round(self.file_size / 1024, 1)


class AIConversation(models.Model):
    dataset   = models.ForeignKey(UploadedDataset, on_delete=models.CASCADE, related_name='conversations')
    question  = models.TextField()
    answer    = models.TextField()
    asked_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-asked_at']

    def __str__(self):
        return f"Q: {self.question[:60]}"
