import pandas as pd
from glob import glob
import os
import tkinter
import csv
import tkinter as tk
from tkinter import *


# FIX: attendance_path passed in — no hardcoded paths
def subjectchoose(text_to_speech, attendance_path):

    def calculate_attendance():
        Subject = tx.get().strip()
        if Subject == "":
            text_to_speech("Please enter the subject name.")
            return

        # FIX: use os.path.join for cross-platform compatibility
        pattern = os.path.join(attendance_path, Subject, f"{Subject}*.csv")
        filenames = glob(pattern)

        if not filenames:
            text_to_speech(f"No attendance files found for {Subject}.")
            return

        df = [pd.read_csv(f) for f in filenames]
        newdf = df[0]
        for i in range(1, len(df)):
            newdf = newdf.merge(df[i], how="outer")
        newdf.fillna(0, inplace=True)
        newdf["Attendance"] = 0
        for i in range(len(newdf)):
            newdf.at[i, "Attendance"] = (
                str(int(round(newdf.iloc[i, 2:-1].mean() * 100))) + "%"
            )

        out_csv = os.path.join(attendance_path, Subject, "attendance.csv")
        newdf.to_csv(out_csv, index=False)

        root = tkinter.Tk()
        root.title(f"Attendance of {Subject}")
        root.configure(background="black")
        with open(out_csv, newline="") as file:
            reader = csv.reader(file)
            for r, col in enumerate(reader):
                for c, row in enumerate(col):
                    tkinter.Label(root, width=10, height=1, fg="yellow",
                                  font=("times", 15, "bold"), bg="black",
                                  text=row, relief=tkinter.RIDGE).grid(row=r, column=c)
        root.mainloop()

    # ---- Subject chooser window ----
    subject = Tk()
    subject.title("Subject...")
    subject.geometry("580x320")
    subject.resizable(0, 0)
    subject.configure(background="black")

    titl = tk.Label(subject, bg="black", relief=RIDGE, bd=10, font=("arial", 30))
    titl.pack(fill=X)
    titl = tk.Label(subject, text="Which Subject Attendance?",
                    bg="black", fg="green", font=("arial", 25))
    titl.place(x=100, y=12)

    def Attf():
        sub = tx.get().strip()
        if sub == "":
            text_to_speech("Please enter the subject name.")
        else:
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

    tk.Button(subject, text="View Attendance", command=calculate_attendance, bd=7,
              font=("times new roman", 15), bg="black", fg="yellow",
              height=2, width=12, relief=RIDGE).place(x=195, y=170)

    subject.mainloop()
