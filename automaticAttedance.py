import tkinter as tk
from tkinter import *
import os, cv2
import csv
import numpy as np
from PIL import ImageTk, Image
import pandas as pd
import datetime
import time
import tkinter.ttk as tkk
import tkinter.font as font


# FIX: all paths are now passed in as parameters — no hardcoded paths
def subjectChoose(text_to_speech, haarcasecade_path, trainimagelabel_path,
                  studentdetail_path, attendance_path):

    def FillAttendance():
        sub = tx.get().strip()
        if sub == "":
            text_to_speech("Please enter the subject name.")
            return

        try:
            recognizer = cv2.face.LBPHFaceRecognizer_create()
            try:
                recognizer.read(trainimagelabel_path)
            except Exception:
                e = "Model not found. Please train the model first."
                Notifica.configure(text=e, bg="black", fg="yellow",
                                   width=33, font=("times", 15, "bold"))
                Notifica.place(x=20, y=250)
                text_to_speech(e)
                return

            faceCascade = cv2.CascadeClassifier(haarcasecade_path)
            df = pd.read_csv(studentdetail_path)
            df.columns = df.columns.str.strip()

            cam = cv2.VideoCapture(0)
            font_cv = cv2.FONT_HERSHEY_SIMPLEX
            col_names = ["Enrollment", "Name"]
            attendance = pd.DataFrame(columns=col_names)

            # FIX: 20-second window; was already fine but made clearer
            deadline = time.time() + 20

            while True:
                ret, im = cam.read()
                if not ret:
                    break
                gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
                faces = faceCascade.detectMultiScale(gray, 1.2, 5)

                for (x, y, w, h) in faces:
                    face_id, conf = recognizer.predict(gray[y: y + h, x: x + w])
                    if conf < 70:
                        ts = time.time()
                        date = datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
                        match = df.loc[df["Enrollment"] == face_id, "Name"]
                        name = match.values[0] if len(match) else "Unknown"
                        label_text = f"{face_id}-{name}"
                        attendance.loc[len(attendance)] = [face_id, name]
                        cv2.rectangle(im, (x, y), (x + w, y + h), (0, 200, 0), 4)
                        cv2.putText(im, label_text, (x, y - 10),
                                    font_cv, 0.8, (255, 255, 0), 2)
                    else:
                        cv2.rectangle(im, (x, y), (x + w, y + h), (0, 25, 255), 4)
                        cv2.putText(im, "Unknown", (x, y - 10),
                                    font_cv, 0.8, (0, 25, 255), 2)

                attendance = attendance.drop_duplicates(["Enrollment"], keep="first")
                cv2.imshow("Filling Attendance — press ESC to stop", im)

                if time.time() > deadline:
                    break
                if cv2.waitKey(30) & 0xFF == 27:
                    break

            cam.release()
            cv2.destroyAllWindows()

            if attendance.empty:
                msg = "No faces recognised. Attendance not saved."
                Notifica.configure(text=msg, bg="black", fg="yellow",
                                   width=33, font=("times", 15, "bold"))
                Notifica.place(x=20, y=250)
                text_to_speech(msg)
                return

            ts = time.time()
            date = datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
            timeStamp = datetime.datetime.fromtimestamp(ts).strftime("%H:%M:%S")
            Hour, Minute, Second = timeStamp.split(":")
            attendance[date] = 1

            # FIX: use os.path.join — no more hardcoded backslashes
            sub_path = os.path.join(attendance_path, sub)
            os.makedirs(sub_path, exist_ok=True)
            fileName = os.path.join(
                sub_path,
                f"{sub}_{date}_{Hour}-{Minute}-{Second}.csv"
            )
            attendance.to_csv(fileName, index=False)

            m = f"Attendance filled successfully for {sub}"
            Notifica.configure(text=m, bg="black", fg="yellow",
                               width=33, relief=RIDGE, bd=5, font=("times", 15, "bold"))
            Notifica.place(x=20, y=250)
            text_to_speech(m)

            # Show attendance table
            import tkinter as tkinter2
            root2 = tkinter2.Tk()
            root2.title(f"Attendance of {sub}")
            root2.configure(background="black")
            with open(fileName, newline="") as file:
                reader = csv.reader(file)
                for r, col in enumerate(reader):
                    for c, row in enumerate(col):
                        tkinter2.Label(root2, width=10, height=1, fg="yellow",
                                       font=("times", 15, "bold"), bg="black",
                                       text=row, relief=tkinter2.RIDGE).grid(row=r, column=c)
            root2.mainloop()

        except Exception as ex:
            msg = f"Error: {ex}"
            text_to_speech("Something went wrong while filling attendance.")
            cv2.destroyAllWindows()

    # ---- Subject chooser window ----
    subject = Tk()
    subject.title("Subject...")
    subject.geometry("580x320")
    subject.resizable(0, 0)
    subject.configure(background="black")

    titl = tk.Label(subject, bg="black", relief=RIDGE, bd=10, font=("arial", 30))
    titl.pack(fill=X)
    titl = tk.Label(subject, text="Enter the Subject Name",
                    bg="black", fg="green", font=("arial", 25))
    titl.place(x=160, y=12)

    Notifica = tk.Label(subject, text="", bg="black", fg="yellow",
                        width=33, height=2, font=("times", 15, "bold"))

    def Attf():
        sub = tx.get().strip()
        if sub == "":
            text_to_speech("Please enter the subject name.")
        else:
            # FIX: use os.path.join + os.startfile
            os.startfile(os.path.join(attendance_path, sub))

    tk.Button(subject, text="Check Sheets", command=Attf, bd=7,
              font=("times new roman", 15), bg="black", fg="yellow",
              height=2, width=10, relief=RIDGE).place(x=360, y=170)

    tk.Label(subject, text="Enter Subject", width=10, height=2, bg="black",
             fg="yellow", bd=5, relief=RIDGE,
             font=("times new roman", 15)).place(x=50, y=100)

    tx = tk.Entry(subject, width=15, bd=5, bg="black", fg="yellow",
                  relief=RIDGE, font=("times", 30, "bold"))
    tx.place(x=190, y=100)

    tk.Button(subject, text="Fill Attendance", command=FillAttendance, bd=7,
              font=("times new roman", 15), bg="black", fg="yellow",
              height=2, width=12, relief=RIDGE).place(x=195, y=170)

    subject.mainloop()
