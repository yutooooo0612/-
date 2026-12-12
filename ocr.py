#ocr.py

import os
import cv2
from picamera2 import Picamera2
from libcamera import controls
from PIL import Image
import pytesseract
import RPi.GPIO as GPIO
from time import sleep

import speak

BUTTON_PIN = 21
IMAGE_FILE = "/home/yuito/mojininshiki/test.jpg"


def ocr_image(image_path):
    try:
        img = Image.open(image_path)
        return pytesseract.image_to_string(img, lang="jpn")
    except Exception as e:
        return f"OCRエラー: {e}"


def main():
    picam2 = None

    GPIO.setmode(GPIO.BCM)
    GPIO.setup(
        BUTTON_PIN,
        GPIO.IN,
        pull_up_down=GPIO.PUD_UP
    )

    try:
        # カメラを一度だけ起動
        picam2 = Picamera2()
        picam2.configure(
            picam2.create_preview_configuration(
                main={
                    "format": "XRGB8888",
                    "size": (640, 480)
                }
            )
        )
        picam2.start()
        sleep(1)

        try:
            picam2.set_controls({
                "AfMode": controls.AfModeEnum.Continuous,
                "AfSpeed": controls.AfSpeedEnum.Fast
            })
        except Exception as e:
            print("オートフォーカス設定をスキップ:", e)

        print("GP21のボタンで撮影します")
        print("終了するには Ctrl+C")

        while True:
            # プレビュー表示
            frame = picam2.capture_array()
            cv2.imshow("Camera", frame)
            cv2.waitKey(1)

            # ボタンが押されたら撮影
            if GPIO.input(BUTTON_PIN) == GPIO.LOW:
                sleep(0.05)

                if GPIO.input(BUTTON_PIN) != GPIO.LOW:
                    continue

                picam2.capture_file(IMAGE_FILE)
                print("\n撮影成功！")

                # ボタンを離すまで待機
                while GPIO.input(BUTTON_PIN) == GPIO.LOW:
                    sleep(0.01)

                print(f"\n[{IMAGE_FILE}] を読み込み中...")
                result = ocr_image(IMAGE_FILE)

                print("\n--- OCR認識結果 ---")
                print(result)

                # OCRエラーの場合は読み上げない
                if result.startswith("OCRエラー:"):
                    print("OCRに失敗しました")
                    continue

                yomiage = " ".join(result.split())

                if not yomiage:
                    print("読み上げる文章がありません")
                    continue

                print("\n--- AquesTalk Pi 読み上げ開始 ---")

                try:
                    speak.start(yomiage)
                except Exception as e:
                    print("読み上げエラー:", e)

                print("\n読み上げ完了！ 次の撮影を待ちます。")

    except KeyboardInterrupt:
        print("\n終了します")

    finally:
        if picam2 is not None:
            try:
                picam2.stop()
            except Exception:
                pass

            try:
                picam2.close()
            except Exception:
                pass

        cv2.destroyAllWindows()
        GPIO.cleanup()


if __name__ == "__main__":
    main()

