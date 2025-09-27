from django.db import models

class UploadedFile(models.Model):
    file_name = models.CharField(max_length=255)
    upload_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50, default='processing')
    # --- NEW FIELDS FOR FILTERING ---
    author = models.CharField(max_length=100, blank=True, null=True)
    category = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return self.file_name

class TextChunk(models.Model):
    source_file = models.ForeignKey(UploadedFile, on_delete=models.CASCADE)
    chunk_text = models.TextField()
    # --- FIELD REMOVED ---
    # The vector_id field has been removed. We will use the model's own 'id'
    # as the unique identifier for the FAISS index.

    def __str__(self):
        # The __str__ method now just shows the primary key 'id'
        return f"Chunk from {self.source_file.file_name} (ID: {self.id})"