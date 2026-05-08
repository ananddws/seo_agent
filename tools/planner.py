from typing import List, Dict, Any
from dataclasses import dataclass
from enum import Enum

class TaskStatus(Enum):
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    DONE = "Done"
    FAILED = "Failed"

class TaskPriority(Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"

@dataclass
class Task:
    id: str
    name: str
    description: str
    priority: TaskPriority
    status: TaskStatus
    dependencies: List[str] = None
    estimated_time: int = 0  # minutes
    actual_time: int = 0
    result: Any = None
    error: str = None

class Planner:
    def __init__(self):
        self.tasks: Dict[str, Task] = {}
        self.execution_order: List[str] = []
    
    def create_seo_analysis_plan(self, input_type: str, input_source: str) -> List[Task]:
        """Create a comprehensive SEO analysis plan"""
        tasks = []
        
        # Input processing task
        tasks.append(Task(
            id="input_processing",
            name="Input Processing",
            description=f"Process {input_type} from {input_source}",
            priority=TaskPriority.HIGH,
            status=TaskStatus.PENDING,
            estimated_time=5
        ))
        
        # Technical SEO analysis task
        tasks.append(Task(
            id="technical_seo_analysis",
            name="Technical SEO Analysis",
            description="Analyze technical SEO aspects using AI Studio",
            priority=TaskPriority.HIGH,
            status=TaskStatus.PENDING,
            dependencies=["input_processing"],
            estimated_time=10
        ))
        
        # On-Page SEO analysis task
        tasks.append(Task(
            id="onpage_seo_analysis",
            name="On-Page SEO Analysis",
            description="Analyze on-page SEO elements using AI Studio",
            priority=TaskPriority.HIGH,
            status=TaskStatus.PENDING,
            dependencies=["input_processing"],
            estimated_time=10
        ))
        
        # Validation task
        tasks.append(Task(
            id="validation",
            name="Response Validation",
            description="Validate AI Studio responses",
            priority=TaskPriority.MEDIUM,
            status=TaskStatus.PENDING,
            dependencies=["technical_seo_analysis", "onpage_seo_analysis"],
            estimated_time=5
        ))
        
        # Report generation task
        tasks.append(Task(
            id="report_generation",
            name="Report Generation",
            description="Generate Excel report with findings",
            priority=TaskPriority.MEDIUM,
            status=TaskStatus.PENDING,
            dependencies=["validation"],
            estimated_time=5
        ))
        
        # Add tasks to planner
        for task in tasks:
            self.tasks[task.id] = task
        
        # Calculate execution order
        self.execution_order = self._calculate_execution_order()
        
        return tasks
    
    def create_technical_seo_plan(self, input_type: str, input_source: str) -> List[Task]:
        """Create technical SEO only analysis plan"""
        tasks = [
            Task(
                id="input_processing",
                name="Input Processing",
                description=f"Process {input_type} from {input_source}",
                priority=TaskPriority.HIGH,
                status=TaskStatus.PENDING,
                estimated_time=5
            ),
            Task(
                id="technical_seo_analysis",
                name="Technical SEO Analysis",
                description="Analyze technical SEO aspects using AI Studio",
                priority=TaskPriority.HIGH,
                status=TaskStatus.PENDING,
                dependencies=["input_processing"],
                estimated_time=10
            ),
            Task(
                id="validation",
                name="Response Validation",
                description="Validate AI Studio responses",
                priority=TaskPriority.MEDIUM,
                status=TaskStatus.PENDING,
                dependencies=["technical_seo_analysis"],
                estimated_time=5
            ),
            Task(
                id="report_generation",
                name="Report Generation",
                description="Generate Excel report with findings",
                priority=TaskPriority.MEDIUM,
                status=TaskStatus.PENDING,
                dependencies=["validation"],
                estimated_time=5
            )
        ]
        
        for task in tasks:
            self.tasks[task.id] = task
        
        self.execution_order = self._calculate_execution_order()
        return tasks
    
    def create_onpage_seo_plan(self, input_type: str, input_source: str) -> List[Task]:
        """Create on-page SEO only analysis plan"""
        tasks = [
            Task(
                id="input_processing",
                name="Input Processing",
                description=f"Process {input_type} from {input_source}",
                priority=TaskPriority.HIGH,
                status=TaskStatus.PENDING,
                estimated_time=5
            ),
            Task(
                id="onpage_seo_analysis",
                name="On-Page SEO Analysis",
                description="Analyze on-page SEO elements using AI Studio",
                priority=TaskPriority.HIGH,
                status=TaskStatus.PENDING,
                dependencies=["input_processing"],
                estimated_time=10
            ),
            Task(
                id="validation",
                name="Response Validation",
                description="Validate AI Studio responses",
                priority=TaskPriority.MEDIUM,
                status=TaskStatus.PENDING,
                dependencies=["onpage_seo_analysis"],
                estimated_time=5
            ),
            Task(
                id="report_generation",
                name="Report Generation",
                description="Generate Excel report with findings",
                priority=TaskPriority.MEDIUM,
                status=TaskStatus.PENDING,
                dependencies=["validation"],
                estimated_time=5
            )
        ]
        
        for task in tasks:
            self.tasks[task.id] = task
        
        self.execution_order = self._calculate_execution_order()
        return tasks
    
    def _calculate_execution_order(self) -> List[str]:
        """Calculate task execution order based on dependencies"""
        ordered_tasks = []
        remaining_tasks = set(self.tasks.keys())
        
        while remaining_tasks:
            # Find tasks with no unmet dependencies
            ready_tasks = []
            for task_id in remaining_tasks:
                task = self.tasks[task_id]
                if not task.dependencies:
                    ready_tasks.append(task_id)
                else:
                    # Check if all dependencies are completed
                    deps_met = all(dep in ordered_tasks for dep in task.dependencies)
                    if deps_met:
                        ready_tasks.append(task_id)
            
            if not ready_tasks:
                raise ValueError("Circular dependency detected in tasks")
            
            # Sort by priority
            ready_tasks.sort(key=lambda x: {
                TaskPriority.HIGH: 0,
                TaskPriority.MEDIUM: 1,
                TaskPriority.LOW: 2
            }[self.tasks[x].priority])
            
            # Add first ready task
            next_task = ready_tasks[0]
            ordered_tasks.append(next_task)
            remaining_tasks.remove(next_task)
        
        return ordered_tasks
    
    def get_next_task(self) -> Task:
        """Get the next task to execute"""
        if not self.execution_order:
            return None
        
        next_task_id = self.execution_order[0]
        return self.tasks[next_task_id]
    
    def update_task_status(self, task_id: str, status: TaskStatus, result: Any = None, error: str = None) -> None:
        """Update task status and move to next task"""
        if task_id not in self.tasks:
            raise ValueError(f"Task '{task_id}' not found")
        
        self.tasks[task_id].status = status
        self.tasks[task_id].result = result
        self.tasks[task_id].error = error
        
        # Remove from execution order if completed or failed
        if status in [TaskStatus.DONE, TaskStatus.FAILED]:
            if task_id in self.execution_order:
                self.execution_order.remove(task_id)
    
    def get_task_summary(self) -> Dict[str, Any]:
        """Get summary of all tasks"""
        status_counts = {}
        for status in TaskStatus:
            status_counts[status.value] = sum(1 for task in self.tasks.values() if task.status == status)
        
        total_estimated = sum(task.estimated_time for task in self.tasks.values())
        total_actual = sum(task.actual_time for task in self.tasks.values())
        
        return {
            "total_tasks": len(self.tasks),
            "status_counts": status_counts,
            "estimated_time": total_estimated,
            "actual_time": total_actual,
            "execution_order": self.execution_order,
            "tasks": {
                task_id: {
                    "name": task.name,
                    "status": task.status.value,
                    "priority": task.priority.value,
                    "estimated_time": task.estimated_time,
                    "actual_time": task.actual_time,
                    "error": task.error
                }
                for task_id, task in self.tasks.items()
            }
        }
