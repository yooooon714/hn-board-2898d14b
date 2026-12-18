"""콘텐츠 캘린더용 작은 썸네일 만들기.

사용법: python -I tools/thumb.py <원본 그림 경로> <저장 이름>
예:     python -I tools/thumb.py "G:/내 드라이브/또고수_공유/썸네일/18.jpg" ddo-18
→ thumbs/ddo-18.jpg (가운데를 정사각형으로 잘라 240x240, jpg 품질 72, 보통 10~20KB)
영상(mp4)을 주면 2초 지점 한 장면을 뽑아 쓴다(ffmpeg 또는 imageio_ffmpeg 사용).
"""
import os, shutil, subprocess, sys, tempfile
from PIL import Image, ImageOps

SIZE = 240
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    src, name = sys.argv[1], sys.argv[2]
    name = os.path.splitext(os.path.basename(name))[0]
    tmp = None
    if src.lower().endswith((".mp4", ".mov", ".webm", ".mkv")):
        tmp = os.path.join(tempfile.gettempdir(), "cal_thumb_frame.jpg")
        ff = shutil.which("ffmpeg")
        if not ff:
            import imageio_ffmpeg
            ff = imageio_ffmpeg.get_ffmpeg_exe()
        subprocess.run([ff, "-y", "-loglevel", "error", "-ss", "2", "-i", src,
                        "-frames:v", "1", tmp], check=True)
        src = tmp
    im = Image.open(src)
    im = ImageOps.exif_transpose(im).convert("RGB")
    im = ImageOps.fit(im, (SIZE, SIZE), Image.LANCZOS, centering=(0.5, 0.4))
    out = os.path.join(HERE, "thumbs", name + ".jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, "JPEG", quality=72, optimize=True, progressive=True)
    if tmp:
        os.remove(tmp)
    print(f"thumbs/{name}.jpg {os.path.getsize(out)//1024}KB")


if __name__ == "__main__":
    main()
