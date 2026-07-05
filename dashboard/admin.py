from django.contrib import admin
from .models import UploadedDataset, AIConversation

@admin.register(UploadedDataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display  = ('name', 'user', 'row_count', 'col_count', 'uploaded_at')
    list_filter   = ('user',)
    search_fields = ('name',)

@admin.register(AIConversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('dataset', 'question', 'asked_at')
    list_filter  = ('dataset',)
