import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List

app = FastAPI()

DB_PATH = r'C:\Users\Student\Documents\GIZ\GIZBASAD.db'

class NoteCreate(BaseModel):
    title: str = Field(..., min_length=1, alias="TITLE")
    content: str = Field(..., alias="CONTENT")
    is_public: bool = Field(False, alias="IS_PUBLIC")
    class Config:
        populate_by_name = True

class Note(NoteCreate):
    id: int = Field(..., alias="ID")

def get_db_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.get("/")
def read_root():
    return {"message": "Welcome to NoteAPI (SQLite version)"}

@app.get("/notes/", response_model=List[Note])
async def get_notes():
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT ID, TITLE, CONTENT, IS_PUBLIC FROM БОБ")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.post("/notes/", response_model=Note)
async def create_note(note_data: NoteCreate):
    conn = get_db_conn()
    cursor = conn.cursor()
    try:
        query = "INSERT INTO БОБ (TITLE, CONTENT, IS_PUBLIC) VALUES (?, ?, ?)"
        cursor.execute(query, (note_data.title, note_data.content, int(note_data.is_public)))
        conn.commit()
        new_id = cursor.lastrowid
        return {**note_data.dict(), "ID": new_id}
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {e}")
    finally:
        conn.close()

@app.get("/notes/{note_id}", response_model=Note)
async def get_note_by_id(note_id: int):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT ID, TITLE, CONTENT, IS_PUBLIC FROM БОБ WHERE ID = ?", (note_id,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Заметка не найдена")
    return dict(row)

@app.put("/notes/{note_id}", response_model=Note)
async def put_note(note_id: int, updated_note: NoteCreate):
    conn = get_db_conn()
    cursor = conn.cursor()

    cursor.execute("SELECT ID FROM БОБ WHERE ID = ?", (note_id,))
    if cursor.fetchone() is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Заметка для обновления не найдена")

    try:
        query = "UPDATE БОБ SET TITLE = ?, CONTENT = ?, IS_PUBLIC = ? WHERE ID = ?"
        cursor.execute(query, (updated_note.title, updated_note.content, int(updated_note.is_public), note_id))
        conn.commit()
        conn.close()
        return {**updated_note.dict(), "ID": note_id}
    except sqlite3.Error as e:
        conn.close()
        raise HTTPException(status_code=500, detail=f"Ошибка БД: {e}")


@app.delete("/notes/{note_id}")
async def delete_note(note_id: int):
    conn = get_db_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM БОБ WHERE ID = ?", (note_id,))
    row = cursor.fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Заметка для удаления не найдена")
    cursor.execute("DELETE FROM БОБ WHERE ID = ?", (note_id,))
    conn.commit()
    conn.close()
    return {"message": f"Заметка с ID {note_id} успешно удалена", "deleted_note": dict(row)}


if __name__ == "__main__":
    import uvicorn

    # Запуск сервера на порту 8080
    uvicorn.run(app, host="127.0.0.1", port=8080)


