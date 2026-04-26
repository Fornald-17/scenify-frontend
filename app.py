from services.transcribe import transcribe_audio
from services.segment import simple_segment
from services.query_ai import generate_queries_batch_safe, generate_visual_query
from services.visuals import download_videos_parallel
from services.render import create_video


audio_file = "sample.mp3"

#  1. Transcribe
segments = transcribe_audio(audio_file)

# 3. Batch queries
queries = generate_queries_batch_safe(segments)

#  4. Fallback per segment
for i in range(len(queries)):
    if queries[i] is None or len(queries[i].split()) < 2:
        queries[i] = generate_visual_query(segments[i])

print("\nQueries:")
for q in queries:
    print("-", q)

#  5. Parallel download
videos = download_videos_parallel(queries)

#  6. Render
create_video(videos, segments)