import subprocess, os, glob

FFMPEG  = r"d:\bolibook\backend\.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe"
AUDIO   = r"d:\bolibook\Generated Audio November 30, 2026 - 2_04AM.wav"
OUTFILE = r"d:\bolibook\BoliBook_Demo_Video.mp4"
TEMPDIR = r"d:\bolibook\docs\temp_recording"

# Find the recorded webm
webms = sorted(glob.glob(os.path.join(TEMPDIR, "*.webm")))
if not webms:
    raise FileNotFoundError("No webm found in " + TEMPDIR)
RAW = webms[-1]
print("Raw video:", RAW)

# Re-mux: trim 2 seconds from start of video so screen is in sync with audio
cmd = [
    FFMPEG, "-y",
    "-ss", "2",         # skip first 2 seconds of video
    "-i", RAW,
    "-i", AUDIO,
    "-c:v", "libx264",
    "-preset", "fast",
    "-crf", "18",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    OUTFILE
]

result = subprocess.run(cmd, capture_output=True, text=True)
if result.returncode == 0:
    size = os.path.getsize(OUTFILE) / (1024*1024)
    print(f"SUCCESS! {OUTFILE}  ({size:.2f} MB)")
else:
    print("FAILED:", result.stderr[-500:])
