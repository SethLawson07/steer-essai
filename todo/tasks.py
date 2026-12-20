from dataclasses import dataclass, field


@dataclass
class Task:
    id: int
    title: str
    done: bool = False
    priority: bool = False


@dataclass
class TaskList:
    tasks: list[Task] = field(default_factory=list)

    def add(self, title: str) -> Task:
        title = title.strip()
        if not title:
            raise ValueError("Une tâche a besoin d'un titre.")
        task = Task(id=len(self.tasks) + 1, title=title)
        self.tasks.append(task)
        return task

    def complete(self, task_id: int) -> Task:
        for task in self.tasks:
            if task.id == task_id:
                task.done = True
                return task
        raise KeyError(task_id)

    def pending(self) -> list[Task]:
        return [t for t in self.tasks if not t.done]

    def _get(self, task_id: int) -> Task:
        for task in self.tasks:
            if task.id == task_id:
                return task
        raise KeyError(task_id)

    def prioritize(self, task_id: int) -> Task:
        task = self._get(task_id)
        task.priority = True
        return task

    def unprioritize(self, task_id: int) -> Task:
        task = self._get(task_id)
        task.priority = False
        return task

    def pending_prioritized(self) -> list[Task]:
        # sorted() est stable : l'ordre d'ajout est conservé dans chaque groupe.
        return sorted(self.pending(), key=lambda t: not t.priority)
