from flask import Flask, render_template, request, redirect, url_for, abort
import json
import os
from datetime import datetime

app = Flask(__name__)

DATA_DIR = "data"
DATA_FILE = os.path.join(DATA_DIR, "memos.json")


def ensure_data_file():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)


def load_memos():
    ensure_data_file()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, list):
                return []
            return data
    except json.JSONDecodeError:
        return []


def save_memos(memos):
    tmp_path = DATA_FILE + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(memos, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, DATA_FILE)


def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def next_id(memos):
    if not memos:
        return 1
    return max(m["id"] for m in memos) + 1


def find_memo(memos, memo_id):
    for m in memos:
        if m["id"] == memo_id:
            return m
    return None


@app.get("/")
def index():
    memos = load_memos()
    memos.sort(key=lambda m: m.get("updated_at", ""), reverse=True)
    return render_template("index.html", memos=memos)


@app.get("/new")
def new_memo():
    memos = load_memos()
    memo_id = next_id(memos)

    memos.append({
        "id": memo_id,
        "title": "새 메모",
        "content": "",
        "updated_at": now_iso(),
    })
    save_memos(memos)

    return redirect(url_for("edit_memo", memo_id=memo_id))


@app.route("/memo/<int:memo_id>", methods=["GET", "POST"])
def edit_memo(memo_id):
    memos = load_memos()
    memo = find_memo(memos, memo_id)
    if memo is None:
        abort(404)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "")

        memo["title"] = title if title else "제목 없음"
        memo["content"] = content
        memo["updated_at"] = now_iso()

        save_memos(memos)
        return redirect(url_for("index"))

    return render_template("edit.html", memo=memo)


@app.get("/delete/<int:memo_id>")
def delete_memo(memo_id):
    memos = load_memos()
    before = len(memos)
    memos = [m for m in memos if m["id"] != memo_id]
    if len(memos) == before:
        abort(404)

    save_memos(memos)
    return redirect(url_for("index"))


if __name__ == "__main__":
    ensure_data_file()
    app.run(debug=True)
