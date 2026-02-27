import os
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi import HTTPException
from typing import List

app = FastAPI()

DB_FILE = 'db.json'

class Note(BaseModel):
    id: int
    title: str = Field(..., min_length=1, description="Заголовок не может быть пустым")
    content: str
    is_public: bool = False

def init_db():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)


def read_json() -> List[dict]:
    try:
        with open(DB_FILE, 'r', encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def write_json(data):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/")
def read_root():
    return {"message": "Welcome to NoteAPI"}

@app.get("/notes/", response_model=List[Note])
async def get_notes():
    return read_json()

@app.post("/notes/", response_model=Note)
async def create_note(note: Note):
    notes = read_json()
    if any(n['id'] == note.id for n in notes):
        raise HTTPException(status_code=400, detail="Note with this ID already exists")
    notes.append(note.dict())
    write_json(notes)
    return note

@app.get("/notes/{note_id}", response_model=Note)
async def get_note_po_id(note_id: int):
    notes = read_json()
    note = next((n for n in notes if n["id"] == note_id), None)
    if note is None:
        raise HTTPException(status_code=404, detail="Заметка не найдена")
    return note


@app.put("/notes/{note_id}", response_model=Note)
async def put_note(note_id: int, updated_note: Note):
    notes = read_json()
    found_index = None
    for i, note in enumerate(notes):
        if note["id"] == note_id:
            found_index = i
            break
    if found_index is None:
        raise HTTPException(status_code=404, detail="Заметка для обновления не найдена")
    note_dict = updated_note.dict()
    note_dict["id"] = note_id
    notes[found_index] = note_dict
    write_json(notes)
    return note_dict


@app.delete("/notes/{note_id}")
async def delete_note(note_id: int):
    notes = read_json()
    found_index = None
    for i, note in enumerate(notes):
        if note["id"] == note_id:
            found_index = i
            break
    if found_index is None:
        raise HTTPException(status_code=404, detail="Заметка для удаления не найдена")
    deleted_note = notes.pop(found_index)
    write_json(notes)
    return {"message": f"Заметка с ID {note_id} успешно удалена", "deleted_note": deleted_note}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8080)

