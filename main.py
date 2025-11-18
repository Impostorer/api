import os
from dotenv import load_dotenv

# Загружаем переменные окружения ПЕРВЫМ делом
load_dotenv()

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import uvicorn
from models import (
    Subject, Practice, Task, 
    CreateSubject, CreatePractice, CreateTask,
    UpdateSubject, UpdatePractice, UpdateTask
)
from database import db

print("🚀 Запуск School Platform API...")

app = FastAPI(
    title="School Platform API",
    description="API для учебной платформы с полным CRUD",
    version="1.0.0"
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "School Platform API", "version": "1.0.0"}

# ===== SUBJECTS ENDPOINTS =====
@app.get("/subjects", response_model=List[Subject])
async def get_all_subjects():
    """Получить все учебные предметы"""
    return db.get_all_subjects()

@app.get("/subjects/{subject_id}", response_model=Subject)
async def get_subject(subject_id: int):
    """Получить предмет по ID"""
    subject = db.get_subject_by_id(subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    return subject

@app.post("/subjects", response_model=Subject, status_code=status.HTTP_201_CREATED)
async def create_subject(subject: CreateSubject):
    """Создать новый учебный предмет"""
    return db.create_subject(subject)

@app.put("/subjects/{subject_id}", response_model=Subject)
async def update_subject(subject_id: int, subject_data: UpdateSubject):
    """Обновить учебный предмет"""
    subject = db.update_subject(subject_id, subject_data)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    return subject

@app.delete("/subjects/{subject_id}")
async def delete_subject(subject_id: int):
    """Удалить учебный предмет и все связанные данные"""
    success = db.delete_subject(subject_id)
    if not success:
        raise HTTPException(status_code=404, detail="Subject not found")
    return {"message": "Subject deleted successfully"}

# ===== PRACTICES ENDPOINTS =====
@app.get("/practices", response_model=List[Practice])
async def get_all_practices():
    """Получить все практические работы"""
    return db.get_all_practices()

@app.get("/practices/subject/{subject_id}", response_model=List[Practice])
async def get_practices_by_subject(subject_id: int):
    """Получить практики по ID предмета"""
    return db.get_practices_by_subject_id(subject_id)

@app.get("/practices/{practice_id}", response_model=Practice)
async def get_practice(practice_id: int):
    """Получить практику по ID"""
    practice = db.get_practice_by_id(practice_id)
    if practice is None:
        raise HTTPException(status_code=404, detail="Practice not found")
    return practice

@app.post("/practices", response_model=Practice, status_code=status.HTTP_201_CREATED)
async def create_practice(practice: CreatePractice):
    """Создать новую практическую работу"""
    subject = db.get_subject_by_id(practice.idSubject)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    return db.create_practice(practice)

@app.put("/practices/{practice_id}", response_model=Practice)
async def update_practice(practice_id: int, practice_data: UpdatePractice):
    """Обновить практическую работу"""
    if practice_data.condition and practice_data.condition not in ["проверено", "не проверено"]:
        raise HTTPException(status_code=400, detail="Condition must be 'проверено' or 'не проверено'")
    
    practice = db.update_practice(practice_id, practice_data)
    if practice is None:
        raise HTTPException(status_code=404, detail="Practice not found")
    return practice

@app.delete("/practices/{practice_id}")
async def delete_practice(practice_id: int):
    """Удалить практическую работу"""
    success = db.delete_practice(practice_id)
    if not success:
        raise HTTPException(status_code=404, detail="Practice not found")
    return {"message": "Practice deleted successfully"}

@app.patch("/practices/{practice_id}/condition")
async def update_practice_condition(practice_id: int, condition: str):
    """Обновить статус проверки практики"""
    if condition not in ["проверено", "не проверено"]:
        raise HTTPException(status_code=400, detail="Condition must be 'проверено' or 'не проверено'")
    
    practice = db.update_practice(practice_id, UpdatePractice(condition=condition))
    if practice is None:
        raise HTTPException(status_code=404, detail="Practice not found")
    return practice

@app.patch("/practices/{practice_id}/toggle-condition")
async def toggle_practice_condition(practice_id: int):
    """Переключить статус проверки практики"""
    practice = db.get_practice_by_id(practice_id)
    if practice is None:
        raise HTTPException(status_code=404, detail="Practice not found")
    
    new_condition = "проверено" if practice.condition == "не проверено" else "не проверено"
    
    updated_practice = db.update_practice(practice_id, UpdatePractice(condition=new_condition))
    return updated_practice

# ДОБАВЛЕНО: Новый endpoint для отметки практики как выполненной
@app.patch("/practices/{practice_id}/complete")
async def complete_practice(practice_id: int):
    """Отметить практику как выполненную"""
    practice = db.complete_practice(practice_id)
    if practice is None:
        raise HTTPException(status_code=404, detail="Practice not found")
    return practice

# ===== TASKS ENDPOINTS =====
@app.get("/tasks", response_model=List[Task])
async def get_all_tasks():
    """Получить все задачи"""
    return db.get_all_tasks()

@app.get("/tasks/practice/{practice_id}", response_model=List[Task])
async def get_tasks_by_practice(practice_id: int):
    """Получить задачи по ID практики"""
    return db.get_tasks_by_practice_id(practice_id)

@app.get("/tasks/{task_id}", response_model=Task)
async def get_task(task_id: int):
    """Получить задачу по ID"""
    task = db.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
async def create_task(task: CreateTask):
    """Создать новую задачу"""
    practice = db.get_practice_by_id(task.idPractice)
    if practice is None:
        raise HTTPException(status_code=404, detail="Practice not found")
    return db.create_task(task)

@app.put("/tasks/{task_id}", response_model=Task)
async def update_task(task_id: int, task_data: UpdateTask):
    """Обновить задачу"""
    task = db.update_task(task_id, task_data)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.delete("/tasks/{task_id}")
async def delete_task(task_id: int):
    """Удалить задачу"""
    success = db.delete_task(task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted successfully"}

# complete_task endpoint УДАЛЕН: функционал перенесен в complete_practice

# Health check endpoint
@app.get("/health")
async def health_check():
    """Проверка здоровья API"""
    return {"status": "healthy", "service": "school-platform-api"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)