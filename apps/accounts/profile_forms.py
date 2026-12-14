from django import forms
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from PIL import Image, ImageOps
from io import BytesIO
from uuid import uuid4
from .profile_models import ProfilePreference

class ProfileForm(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ('first_name','last_name','email','phone_number')
    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if not email:
            raise forms.ValidationError('Email is required.')
        if self.Meta.model.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Email is already in use.')
        return email

class PictureForm(forms.Form):
    picture = forms.FileField(help_text='JPEG, PNG or WebP; maximum 5 MB and 4096 × 4096 pixels.')
    def clean_picture(self):
        f = self.cleaned_data['picture']
        if f.size > 5 * 1024 * 1024:
            raise forms.ValidationError('Image exceeds 5 MB.')
        try:
            with Image.open(f) as im:
                if im.format not in ('JPEG','PNG','WEBP') or max(im.size) > 4096 or getattr(im,'is_animated',False):
                    raise ValueError('Unsupported image')
                im = ImageOps.exif_transpose(im).convert('RGB')
                im.thumbnail((512,512))
                out = BytesIO()
                im.save(out, format='JPEG', quality=88)
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            raise forms.ValidationError('Invalid or unsupported image.') from exc
        return ContentFile(out.getvalue(), name=f'{uuid4().hex}.jpg')

class PreferenceForm(forms.ModelForm):
    class Meta:
        model = ProfilePreference
        fields = ('theme',)
