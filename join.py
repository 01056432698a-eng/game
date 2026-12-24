"""회원가입 입력 화면.  main.py에서 불러서 사용"""
import hashlib                  # 비밀번호를 해시로 바꾸는 도구
import json                     # 딕셔너리를 파일로 저장하는 도구
import re
import tkinter as tk
from pathlib import Path        # 파일 경로를 다루는 도구
from tkinter import messagebox

# 가입 자료 파일: join.py와 같은 폴더에 저장
USER_FILE = Path(__file__).with_name("users.json")

FIELDS = [
    ("아이디 (영문·숫자 4~16자)", "user_id", ""),
    ("비밀번호", "password", "*"),
    ("비밀번호 확인", "password_check", "*"),
    ("이름", "name", ""),
    ("이메일", "email", ""),
]


def hash_pw(user_id, password):
    """비밀번호를 해시로 바꾼다. 같은 입력이면 항상 같은 결과가 나온다."""
    return hashlib.pbkdf2_hmac("sha256", password.encode(), user_id.encode(), 100_000).hex()


def load():
    """저장된 회원 목록을 불러온다."""
    dp = {"fromis9": {"pw": hash_pw("fromis9", "1234")}}  # 기본 계정
    if USER_FILE.exists():                                # 저장 파일이 있으면
        text = USER_FILE.read_text(encoding="utf-8").strip()  # 앞뒤 공백, 빈 줄 제거
        if text:                                          # 내용이 있을 때만 합치기
            dp.update(json.loads(text))
    return dp


def save(dp):
    """회원 목록을 파일에 저장한다."""
    text = json.dumps(dp, ensure_ascii=False, indent=2)  # 한글이 깨지지 않게
    USER_FILE.write_text(text, encoding="utf-8")


def check(data):
    """문제가 있으면 안내 문구를, 없으면 None을 돌려준다."""
    if not re.fullmatch(r"[A-Za-z0-9]{4,16}", data["user_id"]):
        return "아이디는 영문·숫자 4~16자로 입력하세요."
    elif not data["password"]:
        return "비밀번호를 입력하세요."
    elif data["password"] != data["password_check"]:
        return "비밀번호가 서로 다릅니다."
    elif not data["name"].strip():
        return "이름을 입력하세요."
    elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data["email"]):
        return "이메일 형식이 올바르지 않습니다."
    else:
        return None


def main(dp):
    """가입에 성공하면 dp에 추가하고 파일에 저장한다."""
    root = tk.Tk()
    root.title("회원가입")
    root.resizable(False, False)

    frame = tk.Frame(root, padx=30, pady=20)
    frame.pack()

    entries = {}
    for label, key, mask in FIELDS:
        tk.Label(frame, text=label, anchor="w").pack(fill="x", pady=(8, 2))
        entries[key] = tk.Entry(frame, width=32, show=mask)
        entries[key].pack()

    def submit(event=None):
        data = {key: entry.get() for key, entry in entries.items()}
        error = check(data)
        if not error and data["user_id"] in dp:
            error = "이미 사용 중인 아이디입니다."
        if error:
            messagebox.showwarning("확인", error)
            return
        # 회원 한 명의 자료 추가
        dp[data["user_id"]] = {
            "pw": hash_pw(data["user_id"], data["password"]),
            "name": data["name"],
            "email": data["email"],
        }
        save(dp)  # 파일에 저장
        messagebox.showinfo("완료", f"{data['user_id']}님, 가입이 완료됐습니다.")
        root.destroy()

    tk.Button(frame, text="가입하기", command=submit).pack(fill="x", pady=(16, 0))
    root.bind("<Return>", submit)
    entries["user_id"].focus()
    root.mainloop()