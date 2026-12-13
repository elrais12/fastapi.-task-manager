from dataclasses import asdict
from fastapi import FastAPI, HTTPException

from task_manager.models import Task
from task_manager.schemas import TaskCreate, TaskResponse, TaskUpdate


app = FastAPI()

tasks_db: dict[int, Task] = {}


def _next_task_id(store: dict[int, Task]) -> int:
    return len(store) + 1


@app.post("/tasks", response_model=TaskResponse, status_code=201)
def create_task(payload: TaskCreate) -> TaskResponse:
    raw_data = payload.model_dump()
    if raw_data.get("description") is None:
        raw_data["description"] = "No description"

    new_id = _next_task_id(tasks_db)
    task = Task(
        task_id=new_id,
        title=raw_data["title"],
        priority=raw_data["priority"],
        description=raw_data["description"],
        status="pending",
    )
    tasks_db[new_id] = task
    return TaskResponse(**asdict(task))


@app.get("/tasks", response_model=list[TaskResponse])
def list_tasks() -> list[TaskResponse]:
    result: list[TaskResponse] = []
    for item in tasks_db.values():
        result.append(TaskResponse(**asdict(item)))
    return result


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int) -> dict[str, str]:
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    del tasks_db[task_id]
    return {"message": f"Task {task_id} deleted successfully"}


@app.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, updates: TaskUpdate) -> TaskResponse:
    existing = tasks_db.get(task_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Task not found")

    patch_data = updates.model_dump(exclude_unset=True)
    if "description" in patch_data and patch_data["description"] is None:
        patch_data["description"] = "No description"

    merged = {**asdict(existing), **patch_data}
    updated_task = Task(**merged)
    tasks_db[task_id] = updated_task
    return TaskResponse(**asdict(updated_task))
