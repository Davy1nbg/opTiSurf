import json
from PyQt6.QtCore import QObject, pyqtSignal

class TaskListManager(QObject):
    tasks_changed = pyqtSignal()
    categories_changed = pyqtSignal()

    def __init__(self, filename="tasks.json", parent=None):
        super().__init__(parent)
        self.filename = filename
        self.tasks = []
        self.categories = []
        self.load_data()

    def load_data(self):
        try:
            with open(self.filename, 'r') as f:
                data = json.load(f)
                self.tasks = data.get("tasks", [])
                self.categories = data.get("categories", [])
        except FileNotFoundError:
            self.tasks = []
            self.categories = ["Default"]
            self.save_data()

    def save_data(self):
        with open(self.filename, 'w') as f:
            data = {
                "tasks": self.tasks,
                "categories": self.categories
            }
            json.dump(data, f, indent=4)

    def add_task(self, text, category):
        if category not in self.categories:
            self.add_category(category)
        task = {"text": text, "is_done": False, "category": category}
        self.tasks.append(task)
        self.save_data()
        self.tasks_changed.emit()

    def edit_task(self, index, new_text, new_category):
        if 0 <= index < len(self.tasks):
            if new_category not in self.categories:
                self.add_category(new_category)
            self.tasks[index]["text"] = new_text
            self.tasks[index]["category"] = new_category
            self.save_data()
            self.tasks_changed.emit()

    def delete_task(self, index):
        if 0 <= index < len(self.tasks):
            del self.tasks[index]
            self.save_data()
            self.tasks_changed.emit()

    def toggle_task_done(self, index):
        if 0 <= index < len(self.tasks):
            self.tasks[index]["is_done"] = not self.tasks[index]["is_done"]
            self.save_data()
            self.tasks_changed.emit()

    def add_category(self, category_name):
        if category_name not in self.categories:
            self.categories.append(category_name)
            self.save_data()
            self.categories_changed.emit()

    def remove_category(self, category_name):
        if category_name in self.categories and category_name != "Default":
            self.categories.remove(category_name)
            # Re-assign tasks from the deleted category to "Default"
            for task in self.tasks:
                if task["category"] == category_name:
                    task["category"] = "Default"
            self.save_data()
            self.categories_changed.emit()
            self.tasks_changed.emit()

    def get_tasks_by_category(self, category_name):
        return [task for task in self.tasks if task["category"] == category_name]

    def get_all_categories(self):
        return self.categories
