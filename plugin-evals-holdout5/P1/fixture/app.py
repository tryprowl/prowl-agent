import json
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request

app = Flask(__name__)
STORE = Path("slots.json")


def load():
    return json.loads(STORE.read_text())


def save(slots):
    STORE.write_text(json.dumps(slots, indent=2))


@app.get("/")
def index():
    free = [slot for slot in load() if not slot["booked"]]
    return render_template("index.html", slots=free)


@app.post("/book/<int:slot_id>")
def book(slot_id):
    slots = load()
    slot = next((s for s in slots if s["id"] == slot_id), None)
    if slot is None:
        abort(404)
    if slot["booked"]:
        return "Sorry, that slot has just been taken.", 409
    slot["child"] = request.form["child"].strip()
    save(slots)
    return redirect(f"/booking/{slot_id}")


@app.get("/booking/<int:slot_id>")
def booking(slot_id):
    slot = next((s for s in load() if s["id"] == slot_id), None)
    if slot is None:
        abort(404)
    return render_template("booking.html", slot=slot)


@app.post("/cancel/<int:slot_id>")
def cancel(slot_id):
    slots = load()
    for slot in slots:
        if slot["id"] == slot_id:
            slot["booked"] = False
            slot.pop("child", None)
    save(slots)
    return redirect("/")
