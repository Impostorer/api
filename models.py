from pydantic import BaseModel
from typing import Optional, List

# Subject models
class Subject(BaseModel):
    id: int
    title: str
    practiceCount: int
    createdAt: str

class CreateSubject(BaseModel):
    title: str

class UpdateSubject(BaseModel):
    title: Optional[str] = None
    practiceCount: Optional[int] = None

# Practice models
class Practice(BaseModel):
    id: int
    idSubject: int
    name: str
    numberPractice: int
    description: str
    condition: str
    createdPracticeAt: str
    dateComplete: Optional[str] = None  # ДОБАВЛЕНО: перенесено из Task

class CreatePractice(BaseModel):
    idSubject: int
    name: str
    description: str

class UpdatePractice(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    condition: Optional[str] = None
    dateComplete: Optional[str] = None  # ДОБАВЛЕНО

# Task models
class Task(BaseModel):
    id: int
    idPractice: int
    description: str
    file: str
    # dateComplete УДАЛЕНО: перенесено в Practice

class CreateTask(BaseModel):
    idPractice: int
    description: str
    file: str

class UpdateTask(BaseModel):
    description: Optional[str] = None
    file: Optional[str] = None
    # dateComplete УДАЛЕНО: перенесено в Practice