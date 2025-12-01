from django import forms
from .models import EggImage


class EggImageUploadForm(forms.ModelForm):
    """Form for uploading egg images for fertility detection"""
    
    class Meta:
        model = EggImage
        fields = ['image']
        widgets = {
            'image': forms.FileInput(attrs={
                'class': 'form-control-file',
                'accept': '.jpg,.jpeg,.png',
                'id': 'imageInput'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['image'].label = "Select Egg Image"
        self.fields['image'].help_text = "Upload a clear image of an egg (JPG, JPEG, or PNG format, max 10MB)"
    
    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image:
            # Check file size (10MB limit)
            if image.size > 10 * 1024 * 1024:
                raise forms.ValidationError("Image file too large. Please keep under 10MB.")
            
            # Check file extension
            valid_extensions = ['.jpg', '.jpeg', '.png']
            ext = image.name.lower().split('.')[-1]
            if f'.{ext}' not in valid_extensions:
                raise forms.ValidationError("Invalid file format. Please upload JPG, JPEG, or PNG files only.")
        
        return image