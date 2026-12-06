import sys
from task1.run import Task1Demo
from task2.run import Task2Experiment
from task3.run import Task3Experiment

class App:
    def __init__(self):
        self._tasks = {
            "1": Task1Demo(),
            "2": Task2Experiment(),
            "3": Task3Experiment(),
        }

    def run_task(self, key):
        try:
            self._tasks[key].run()
        except ModuleNotFoundError as error:
            print(f"\nError: missing dependency ({error}).")
            print("Install it with:  pip3 install python-sat")

    def run_all(self):
        for key in self._tasks:
            self.run_task(key)

    def menu(self):
        while True:
            for key, task in self._tasks.items():
                print(f"  {key}. {task.title}")
            print("  4. Run all 3 tasks")
            print("  0. Exit")
            choice = input("Select: ").strip()
            if choice == "0":
                break
            elif choice == "4":
                self.run_all()
            elif choice in self._tasks:
                self.run_task(choice)
            else:
                print("Invalid option, please enter a number from 0 to 4.")


if __name__ == "__main__":
    app = App()
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        app.run_all() if arg == "all" else app.run_task(arg)
    else:
        app.menu()
