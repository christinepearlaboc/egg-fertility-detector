from django.db import models
from django.core.validators import FileExtensionValidator
from django.contrib.auth.models import User
import uuid


class AnalysisBatch(models.Model):
    """Model to store batch analysis sessions"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='batches')
    created_at = models.DateTimeField(auto_now_add=True)
    total_eggs = models.IntegerField(default=0)
    fertile_count = models.IntegerField(default=0)
    infertile_count = models.IntegerField(default=0)
    notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Batch {self.id} - {self.user.username} ({self.total_eggs} eggs)"


class EggImage(models.Model):
    """Model to store uploaded egg images and detection results"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    batch = models.ForeignKey(AnalysisBatch, on_delete=models.CASCADE, related_name='images', null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='egg_images', null=True, blank=True)
    image = models.ImageField(
        upload_to='egg_images/',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png'])],
        help_text="Upload an egg image (JPG, JPEG, or PNG format)"
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    # Detection results
    is_processed = models.BooleanField(default=False)
    is_fertile = models.BooleanField(null=True, blank=True)
    confidence_score = models.FloatField(null=True, blank=True)
    detection_notes = models.TextField(blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-uploaded_at']
    
    def __str__(self):
        status = "Processed" if self.is_processed else "Pending"
        return f"Egg Image {self.id} - {status}"
    
    @property
    def fertility_status(self):
        """Return human-readable fertility status"""
        if not self.is_processed:
            return "Processing..."
        elif self.is_fertile is None:
            return "Unable to determine"
        elif self.is_fertile:
            return "Fertile"
        else:
            return "Not Fertile"
    
    @property
    def confidence_percentage(self):
        """Return confidence as percentage"""
        if self.confidence_score is not None:
            return round(self.confidence_score * 100, 2)
        return None
