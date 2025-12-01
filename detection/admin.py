from django.contrib import admin
from .models import EggImage


@admin.register(EggImage)
class EggImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'uploaded_at', 'is_processed', 'fertility_status', 'confidence_percentage', 'processed_at']
    list_filter = ['is_processed', 'is_fertile', 'uploaded_at', 'processed_at']
    search_fields = ['id', 'detection_notes']
    readonly_fields = ['id', 'uploaded_at', 'processed_at']
    
    fieldsets = (
        ('Image Information', {
            'fields': ('id', 'image', 'uploaded_at')
        }),
        ('Detection Results', {
            'fields': ('is_processed', 'is_fertile', 'confidence_score', 'detection_notes', 'processed_at'),
            'classes': ('collapse',)
        }),
    )
    
    def fertility_status(self, obj):
        return obj.fertility_status
    fertility_status.short_description = 'Fertility Status'
    
    def confidence_percentage(self, obj):
        if obj.confidence_percentage is not None:
            return f"{obj.confidence_percentage}%"
        return "N/A"
    confidence_percentage.short_description = 'Confidence'
