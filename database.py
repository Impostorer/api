import json
import os
from datetime import datetime
from typing import List, Optional
from models import Subject, Practice, Task, CreateSubject, CreatePractice, CreateTask, UpdateSubject, UpdatePractice, UpdateTask

class JSONDatabase:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.subjects_file = os.path.join(data_dir, "subjects.json")
        self.practices_file = os.path.join(data_dir, "practices.json")
        self.tasks_file = os.path.join(data_dir, "tasks.json")
        
        os.makedirs(data_dir, exist_ok=True)
        self._initialize_files()

    def _initialize_files(self):
        """Инициализирует JSON файлы с пустыми данными при первом запуске"""
        # Создаем пустые файлы если их нет
        if not os.path.exists(self.subjects_file):
         self._write_json(self.subjects_file, [])
    
        if not os.path.exists(self.practices_file):
            self._write_json(self.practices_file, [])
    
        if not os.path.exists(self.tasks_file):
            self._write_json(self.tasks_file, [])

    def _read_json(self, file_path: str) -> List[dict]:
        """Читает JSON файл и возвращает список словарей"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _write_json(self, file_path: str, data: List[dict]):
        """Записывает данные в JSON файл"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def _get_next_id(self, items: List[dict]) -> int:
        """Получает следующий ID для нового элемента"""
        if not items:
            return 0
        return max(item.get('id', 0) for item in items) + 1

    # ===== SUBJECTS CRUD =====
    def get_all_subjects(self) -> List[Subject]:
        """Получить все предметы"""
        data = self._read_json(self.subjects_file)
        return [Subject(**item) for item in data]

    def get_subject_by_id(self, subject_id: int) -> Optional[Subject]:
        """Получить предмет по ID"""
        subjects = self.get_all_subjects()
        for subject in subjects:
            if subject.id == subject_id:
                return subject
        return None

    def create_subject(self, subject_data: CreateSubject) -> Subject:
        """Создать новый предмет"""
        subjects_data = self._read_json(self.subjects_file)
        new_id = self._get_next_id(subjects_data)
        
        new_subject = Subject(
            id=new_id,
            title=subject_data.title,
            practiceCount=0,
            createdAt=self._get_current_date()
        )
        
        subjects_data.append(new_subject.dict())
        self._write_json(self.subjects_file, subjects_data)
        return new_subject

    def update_subject(self, subject_id: int, subject_data: UpdateSubject) -> Optional[Subject]:
        """Обновить предмет"""
        subjects_data = self._read_json(self.subjects_file)
        subject_found = False
        
        for subject in subjects_data:
            if subject['id'] == subject_id:
                if subject_data.title is not None:
                    subject['title'] = subject_data.title
                if subject_data.practiceCount is not None:
                    subject['practiceCount'] = subject_data.practiceCount
                subject_found = True
                break
        
        if subject_found:
            self._write_json(self.subjects_file, subjects_data)
            return self.get_subject_by_id(subject_id)
        return None

    def delete_subject(self, subject_id: int) -> bool:
        """Удалить предмет и все связанные практики и задачи"""
        subjects_data = self._read_json(self.subjects_file)
        original_length = len(subjects_data)
        
        # Удаляем предмет
        subjects_data = [s for s in subjects_data if s['id'] != subject_id]
        
        if len(subjects_data) < original_length:
            self._write_json(self.subjects_file, subjects_data)
            
            # Удаляем связанные практики
            practices_data = self._read_json(self.practices_file)
            practices_to_delete = [p for p in practices_data if p['idSubject'] == subject_id]
            practice_ids_to_delete = [p['id'] for p in practices_to_delete]
            
            practices_data = [p for p in practices_data if p['idSubject'] != subject_id]
            self._write_json(self.practices_file, practices_data)
            
            # Удаляем связанные задачи
            tasks_data = self._read_json(self.tasks_file)
            tasks_data = [t for t in tasks_data if t['idPractice'] not in practice_ids_to_delete]
            self._write_json(self.tasks_file, tasks_data)
            
            return True
        return False

    def update_subject_practice_count(self, subject_id: int):
        """Обновить счетчик практик для предмета"""
        subjects_data = self._read_json(self.subjects_file)
        practices = self.get_practices_by_subject_id(subject_id)
        
        for subject in subjects_data:
            if subject['id'] == subject_id:
                subject['practiceCount'] = len(practices)
                break
        
        self._write_json(self.subjects_file, subjects_data)

    # ===== PRACTICES CRUD =====
    def get_all_practices(self) -> List[Practice]:
        """Получить все практики"""
        data = self._read_json(self.practices_file)
        return [Practice(**item) for item in data]

    def get_practices_by_subject_id(self, subject_id: int) -> List[Practice]:
        """Получить практики по ID предмета"""
        practices = self.get_all_practices()
        return [p for p in practices if p.idSubject == subject_id]

    def get_practice_by_id(self, practice_id: int) -> Optional[Practice]:
        """Получить практику по ID"""
        practices = self.get_all_practices()
        for practice in practices:
            if practice.id == practice_id:
                return practice
        return None

    def create_practice(self, practice_data: CreatePractice) -> Practice:
        """Создать новую практику"""
        practices_data = self._read_json(self.practices_file)
        new_id = self._get_next_id(practices_data)
        
        # Получаем следующий номер практики для этого предмета
        subject_practices = self.get_practices_by_subject_id(practice_data.idSubject)
        next_number = 1
        if subject_practices:
            next_number = max(p.numberPractice for p in subject_practices) + 1

        new_practice = Practice(
            id=new_id,
            idSubject=practice_data.idSubject,
            name=practice_data.name,
            numberPractice=next_number,
            description=practice_data.description,
            condition="не проверено",
            createdPracticeAt=self._get_current_date(),
            dateComplete=None  # ДОБАВЛЕНО: инициализация поля
        )
        
        practices_data.append(new_practice.dict())
        self._write_json(self.practices_file, practices_data)
        
        # Обновляем счетчик практик в предмете
        self.update_subject_practice_count(practice_data.idSubject)
        
        return new_practice

    def update_practice(self, practice_id: int, practice_data: UpdatePractice) -> Optional[Practice]:
        """Обновить практику"""
        practices_data = self._read_json(self.practices_file)
        practice_found = False
    
        for practice in practices_data:
            if practice['id'] == practice_id:
                if practice_data.name is not None:
                    practice['name'] = practice_data.name
                if practice_data.description is not None:
                    practice['description'] = practice_data.description
                if practice_data.condition is not None:
                    practice['condition'] = practice_data.condition
                if practice_data.dateComplete is not None:  # ДОБАВЛЕНО: обновление dateComplete
                    practice['dateComplete'] = practice_data.dateComplete
                practice_found = True
                break
    
        if practice_found:
            self._write_json(self.practices_file, practices_data)
            return self.get_practice_by_id(practice_id)
        return None

    def delete_practice(self, practice_id: int) -> bool:
        """Удалить практику и все связанные задачи"""
        practices_data = self._read_json(self.practices_file)
        original_length = len(practices_data)
        
        # Находим предмет для обновления счетчика
        practice_to_delete = next((p for p in practices_data if p['id'] == practice_id), None)
        
        practices_data = [p for p in practices_data if p['id'] != practice_id]
        
        if len(practices_data) < original_length:
            self._write_json(self.practices_file, practices_data)
            
            # Удаляем связанные задачи
            tasks_data = self._read_json(self.tasks_file)
            tasks_data = [t for t in tasks_data if t['idPractice'] != practice_id]
            self._write_json(self.tasks_file, tasks_data)
            
            # Обновляем счетчик практик в предмете
            if practice_to_delete:
                self.update_subject_practice_count(practice_to_delete['idSubject'])
            
            return True
        return False
    
    def complete_practice(self, practice_id: int) -> Optional[Practice]:
        """Отметить практику как выполненную"""
        return self.update_practice(practice_id, UpdatePractice(dateComplete=self._get_current_date()))

    # ===== TASKS CRUD =====
    def get_all_tasks(self) -> List[Task]:
        """Получить все задачи"""
        data = self._read_json(self.tasks_file)
        return [Task(**item) for item in data]

    def get_tasks_by_practice_id(self, practice_id: int) -> List[Task]:
        """Получить задачи по ID практики"""
        tasks = self.get_all_tasks()
        return [t for t in tasks if t.idPractice == practice_id]

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        """Получить задачу по ID"""
        tasks = self.get_all_tasks()
        for task in tasks:
            if task.id == task_id:
                return task
        return None

    def create_task(self, task_data: CreateTask) -> Task:
        """Создать новую задачу"""
        tasks_data = self._read_json(self.tasks_file)
        new_id = self._get_next_id(tasks_data)
        
        new_task = Task(
            id=new_id,
            idPractice=task_data.idPractice,
            description=task_data.description,
            file=task_data.file
            # dateComplete УДАЛЕНО: перенесено в Practice
        )
        
        tasks_data.append(new_task.dict())
        self._write_json(self.tasks_file, tasks_data)
        return new_task

    def update_task(self, task_id: int, task_data: UpdateTask) -> Optional[Task]:
        """Обновить задачу"""
        tasks_data = self._read_json(self.tasks_file)
        task_found = False
        
        for task in tasks_data:
            if task['id'] == task_id:
                if task_data.description is not None:
                    task['description'] = task_data.description
                if task_data.file is not None:
                    task['file'] = task_data.file
                # dateComplete УДАЛЕНО: больше не обновляем здесь
                task_found = True
                break
        
        if task_found:
            self._write_json(self.tasks_file, tasks_data)
            return self.get_task_by_id(task_id)
        return None

    def delete_task(self, task_id: int) -> bool:
        """Удалить задачу"""
        tasks_data = self._read_json(self.tasks_file)
        original_length = len(tasks_data)
        
        tasks_data = [t for t in tasks_data if t['id'] != task_id]
        
        if len(tasks_data) < original_length:
            self._write_json(self.tasks_file, tasks_data)
            return True
        return False

    # complete_task УДАЛЕН: функционал перенесен в complete_practice

    def _get_current_date(self) -> str:
        """Получить текущую дату в формате DD-MM-YYYY"""
        return datetime.now().strftime("%d-%m-%Y")
    
    pass

# Создаем глобальный экземпляр базы данных
db = JSONDatabase()