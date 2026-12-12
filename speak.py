speak.py

import os
import subprocess
import tempfile

AQUESTALK = "/home/yuito/Downloads/aquestalkpi/bin64/AquesTalkPi"


def start(text):
    text = text.strip()

    if not text:
        print("読み上げる文章がありません")
        return

    wav_data = subprocess.run(
        [AQUESTALK, "-g", "5", text],
        cwd=os.path.dirname(AQUESTALK),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True
    ).stdout

    wav_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".wav", delete=False
        ) as f:
            f.write(wav_data)
            wav_path = f.name

        subprocess.run(
            ["pw-play", wav_path],
            check=True
        )

    except subprocess.CalledProcessError as e:
        print("音声の生成または再生に失敗しました:", e)
        if e.stderr:
            print(e.stderr.decode("utf-8", errors="replace"))

    finally:
        if wav_path and os.path.exists(wav_path):
            os.remove(wav_path)
            
            
start("こんにちは")


























