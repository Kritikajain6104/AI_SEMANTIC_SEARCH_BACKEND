import json
import os
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

# --- Import your modules ---
from core.models import UploadedFile, TextChunk
from core.parsers import parse_pdf
from core.preprocessor import clean_and_chunk_text
from core.embedding import generate_embeddings
from core.indexing import add_to_index, search_index


@csrf_exempt
def upload_view(request):
    if request.method == 'POST' and request.FILES.get('file'):
        uploaded_file = request.FILES['file']
        
        # Temporarily save the file to a path
        file_path = uploaded_file.name
        with open(file_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)

        # Create a record for the file in the database
        db_file = UploadedFile.objects.create(file_name=uploaded_file.name, status='processing')

        try:
            # Standard processing pipeline
            raw_text = parse_pdf(file_path)
            chunks = clean_and_chunk_text(raw_text)
            embeddings = generate_embeddings(chunks)
            
            # --- START: KEY CHANGE ---
            # 1. Save chunks to the database FIRST to get their primary key IDs.
            chunks_to_save = []
            for chunk_text in chunks:
                chunks_to_save.append(TextChunk(source_file=db_file, chunk_text=chunk_text))
            
            # Use bulk_create for efficiency
            saved_chunks = TextChunk.objects.bulk_create(chunks_to_save)
            chunk_ids = [chunk.id for chunk in saved_chunks] # Get the new primary keys

            # 2. Now, add the embeddings AND their corresponding DB IDs to the FAISS index.
            add_to_index(embeddings, chunk_ids)
            # --- END: KEY CHANGE ---

            # Update status and clean up
            db_file.status = 'processed'
            db_file.save()
            os.remove(file_path) # Remove the temporary file

            return JsonResponse({'status': 'success', 'message': f'Processed {len(chunks)} chunks.'})
        
        except Exception as e:
            db_file.status = 'failed'
            db_file.save()
            # Clean up the file even if processing fails
            if os.path.exists(file_path):
                os.remove(file_path)
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request'}, status=400)


@csrf_exempt
def search_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            query = data.get('query')

            if not query:
                return JsonResponse({'error': 'Query not provided'}, status=400)

            # Generate vector for the incoming query
            query_vector = generate_embeddings([query])[0]
            
            # Use the real FAISS search function
            top_vector_ids = search_index(query_vector) 

            # Fetch the corresponding chunks from the database
            results = []
            for chunk_id in top_vector_ids:
                try:
                    # Note: We now search by primary key 'id' not 'vector_id'
                    chunk = TextChunk.objects.get(id=chunk_id)
                    results.append({
                        'text': chunk.chunk_text,
                        'source_file': chunk.source_file.file_name,
                    })
                except TextChunk.DoesNotExist:
                    # This can happen if an ID in FAISS is stale, so we just skip it
                    continue

            return JsonResponse({'results': results})

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'error': 'Invalid request method'}, status=405)