from moviepy import VideoFileClip, concatenate_videoclips, ColorClip
import math
import os
from moviepy import CompositeVideoClip


def create_video(video_paths, segments, output="assets/output/final.mp4"):
    chunk_size = 10
    temp_files = []

    total_chunks = math.ceil(len(video_paths) / chunk_size)

    print("\nTotal chunks:", total_chunks, "\n")

    # STEP 1: render chunks
    for i in range(0, len(video_paths), chunk_size):
        clips = []

        chunk_index = i // chunk_size + 1
        print(f"Rendering chunk {chunk_index}/{total_chunks}")

        chunk_paths = video_paths[i:i+chunk_size]
        chunk_segments = segments[i:i+chunk_size]

        for path, segment in zip(chunk_paths, chunk_segments):
            duration = segment["end"] - segment["start"]

            if duration <= 0:
                duration = 2

            if path is None:
                clip = ColorClip(size=(1280, 720), color=(0, 0, 0)).with_duration(duration)

            else:
                clip = VideoFileClip(path).subclipped(0, duration)

                # keep native aspect ratio (no stretching)
                if clip.w < clip.h:
                    clip = clip.resized(width=720)   # vertical
                else:
                    clip = clip.resized(height=720) #horizontal

                # place inside 16:9 frame
                clip = CompositeVideoClip(
                    [clip.with_position("center")],
                    size=(1280, 720)
                ).with_duration(duration)
                clip = clip.with_duration(duration)

            clips.append(clip)

        chunk_video = concatenate_videoclips(clips)

        temp_file = f"temp_chunk_{i}.mp4"

        print("Writing chunk file...")

        chunk_video.write_videofile(
            temp_file,
            fps=24,
            codec="libx264",
            preset="ultrafast"
        )

        temp_files.append(temp_file)

        # free memory
        for c in clips:
            c.close()
        chunk_video.close()

        print(f"Chunk {chunk_index} done")

    # STEP 2: merge chunks
    print("\nMerging all chunks...")

    final_clips = [VideoFileClip(f) for f in temp_files]
    final_video = concatenate_videoclips(final_clips)

    print("Writing final video...")

    final_video.write_videofile(
        output,
        fps=24,
        codec="libx264",
        preset="ultrafast"
    )

    # close clips
    for f in final_clips:
        f.close()

    # 🔥 CLEANUP TEMP FILES
    print("Cleaning up temp files...")

    for temp in temp_files:
        try:
            os.remove(temp)
        except Exception as e:
            print("Failed to delete:", temp, e)

    print("\nFinal video created:", output)