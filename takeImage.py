import csv
import os, cv2
import numpy as np
import pandas as pd
import datetime
import time


# take Image of user
def TakeImage(l1, l2, haarcasecade_path, trainimage_path, studentdetail_path,
              message, err_screen, text_to_speech):
    if l1 == "" and l2 == "":
        text_to_speech("Please enter your Enrollment Number and Name.")
        err_screen()
        return
    elif l1 == "":
        text_to_speech("Please enter your Enrollment Number.")
        err_screen()
        return
    elif l2 == "":
        text_to_speech("Please enter your Name.")
        err_screen()
        return

    try:
        cam = cv2.VideoCapture(0)
        detector = cv2.CascadeClassifier(haarcasecade_path)
        Enrollment = l1
        Name = l2
        sampleNum = 0
        directory = Enrollment + "_" + Name
        path = os.path.join(trainimage_path, directory)

        if os.path.exists(path):
            msg = "Student data already exists."
            message.configure(text=msg)
            text_to_speech(msg)
            cam.release()
            return

        os.makedirs(path, exist_ok=True)

        while True:
            ret, img = cam.read()
            if not ret:
                break
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = detector.detectMultiScale(gray, 1.3, 5)
            for (x, y, w, h) in faces:
                cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 0), 2)
                sampleNum += 1
                # FIX: removed the stray space after backslash in original path
                img_path = os.path.join(path, f"{Name}_{Enrollment}_{sampleNum}.jpg")
                cv2.imwrite(img_path, gray[y: y + h, x: x + w])
                cv2.imshow("Capturing — press Q to stop", img)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
            elif sampleNum >= 50:
                break

        cam.release()
        cv2.destroyAllWindows()

        # FIX: use passed-in studentdetail_path instead of hardcoded string
        with open(studentdetail_path, "a+", newline="") as csvFile:
            writer = csv.writer(csvFile)
            writer.writerow([Enrollment, Name])

        res = f"Images saved for Enrollment: {Enrollment}  Name: {Name}"
        message.configure(text=res)
        text_to_speech(res)

    except Exception as e:
        err = f"Error: {e}"
        message.configure(text=err)
        text_to_speech("Something went wrong while taking the image.")
