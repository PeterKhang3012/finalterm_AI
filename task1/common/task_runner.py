from abc import ABC, abstractmethod

class TaskRunner(ABC):
    title = "Task"

    @abstractmethod
    def run(self):
        """Run the task: print a sample solution and/or result tables to stdout."""

    @staticmethod
    def print_heading(text):
        print("\n" + "=" * 70)
        print(text)
