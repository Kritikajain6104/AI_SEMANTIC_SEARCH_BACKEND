from django.contrib import admin
from .models import UploadedFile, TextChunk

admin.site.register(UploadedFile)
admin.site.register(TextChunk)