import os
import paramiko
import time
from Main_kernel.SSH_config import ssh_config
from Action_Planner.Planner_Kernel import Action
from Main_kernel.AI_Kernel import AI
from Performer.Clock_holder.Interpreter import Plan
import json
from functools import lru_cache
from pathlib import Path

config = ssh_config()


'''The logic => init file launchess the receiver to be activated. Receiver gets the data and initializes the sequence of the ffuture actions. '''
'''The programm start:'''


MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(MODULE_DIR)

@lru_cache(maxsize=32)
def _discover_project_file(filename):
    if not filename or os.path.sep in filename:
        return None
    for root_dir, _, files in os.walk(PROJECT_ROOT):
        if filename in files:
            return os.path.join(root_dir, filename)
    return None

def _try_read_file(path_candidates):
    for p in path_candidates:
        try:
            with open(p, "r", encoding="utf-8") as f:
                return f.read()
        except (FileNotFoundError, OSError):
            continue
    return None

def read_key_from_JSON(key, filename, unpack=False):
    try:
        with open(filename, "r", encoding="utf-8") as fp:
            config = json.load(fp)

        value = config.get(key, None)
        if value is None:
            return None

        # Если unpack=False, просто вернуть значение как есть
        if not unpack:
            return value

        # unpack=True: пытаемся считать как путь к файлу
        if isinstance(value, str):
            json_dir = os.path.dirname(os.path.abspath(filename))
            candidates = []

            # Проверяем, выглядит ли строка как путь
            if os.path.isabs(value) or "/" in value or "\\" in value or value.endswith((".txt", ".json", ".cfg", ".prompt")):
                if os.path.isabs(value):
                    candidates.append(value)
                else:
                    search_roots = [
                        json_dir,
                        os.getcwd(),
                        os.path.join(json_dir, "PromptInst_holder"),
                    ]
                    for root in search_roots:
                        if root:
                            candidates.append(os.path.join(root, value))

                for path in candidates:
                    if os.path.isfile(path):
                        with open(path, "r", encoding="utf-8") as f:
                            return f.read()

        # если ничего не нашли — вернуть исходное значение
        return value

    except (FileNotFoundError, json.JSONDecodeError):
        return None
    
def split_text(text: str):
    """
    Делит строку на две части по первому разделителю '///'.
    Возвращает (до_разделителя, после_разделителя).
    Если разделителя нет — вторая часть будет пустой.
    """
    parts = text.split("///", 1)
    first = parts[0].strip()
    second = parts[1].strip() if len(parts) > 1 else ""
    return first, second


# Пример использования

class Receiver():
    def __init__(self, Plan_RAW=None, Plan_Cooked=None, plan_dir=None):
        self.Plan_RAW = Plan_RAW
        self.Plan_Cooked = Plan_Cooked
        self.plan_dir = plan_dir
    def get_data(self, txt=False):
        if txt == False:
            data = input("Enter the valid data for operation lauch: ")
            # print("Trying to get your data...")
            if len(data) > 1:
                return data
            else:
                return "TSI"
            print("Data validated")
        else:
            base_dir = Path(MODULE_DIR)
            custom_dir = base_dir / "Custom_Instructions"
            # STRICT PRIORITY ORDER
            search_dirs = [custom_dir]
            scanned_entries = []
            try:
                files = []
                for directory in search_dirs:
                    if directory.exists() and directory.is_dir():
                        scanned_entries.extend([p.name for p in directory.iterdir()])
                        for p in directory.iterdir():
                            # skip hidden and DS_Store
                            if p.name.startswith(".") or p.name == ".DS_Store":
                                continue
                            if not p.is_file():
                                continue
                            # accept .txt/.json/.prompt, but ALSO accept files without suffix to avoid "empty" case
                            if p.suffix.lower() in {".txt", ".json", ".prompt"} or p.suffix == "":
                                files.append(p)
                # debug output to understand why nothing was found
                print(f"[DEBUG] Scanned entries in Custom_Instructions: {scanned_entries}")
                if not files:
                    print(f"[ERROR] Custom_Instructions is empty or missing at: {custom_dir!s}. Put your prompt file there.")
                    return None
                latest = max(files, key=lambda p: p.stat().st_mtime)
                try:
                    prompt = latest.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    prompt = latest.read_text(encoding="utf-8", errors="ignore")
                    print(f"[WARNING] {latest.name} содержит недопустимые символы, проблемные байты пропущены.")
                # Info about which directory was used
                print(f"[INFO] Использован файл из Custom_Instructions: {latest.relative_to(custom_dir)}")
                return str(prompt)
            except Exception as e:
                print(f"[ERROR] {e}")
                return None

            
    def initial_connection(self):
        if config.set_connection("init") == False:
            print("Retrying the connection with different IP...")
            if config.set_connection("extra") == False:
                print("Can't init the connection 👽")
                return False
            else:
                return True
        else:
            print("🛰️ Connection estabilished!")
            return True
    def set_a_plan(self):
        print("🖖🏽Creating the plan for your prompt")
        timestamp = time.strftime("%Y-%m-%d_%H-%M-%S", time.localtime())
        self.plan_dir = os.path.join(current_dir, f"{timestamp}_PlanSteck")
        os.makedirs(self.plan_dir, exist_ok=True)
        self.current_plan = self.plan_dir
        current_RAW_plan = os.path.join(self.plan_dir, "Plan_RAW.txt")
        action = Action(current_RAW_plan)
        self.Plan_RAW = action.Plan_Crafter(pdata)
        # print("\n THE PLAN IS SET:", Plan_RAW)
        print("🔄 Converting your plan")
        self.Plan_Cooked = action.Plan_Converter(self.Plan_RAW)
        # print("\n THE PLAN IS CONVERTED:", Plan_Cooked)

        # print(self.current_plan)
        
        if self.Plan_Cooked is not None and self.Plan_RAW is not None:
            with open(os.path.join(self.plan_dir, "Plan_RAW.txt"), "w") as f:
                f.write(self.Plan_RAW)

            with open(os.path.join(self.plan_dir, "Plan_Cooked.json"), "w") as f:
                f.write(self.Plan_Cooked)

            print("Successfully created the Plan")
            # print('i have created the plan of actions: \n', self.Plan_RAW)
            return True
        else:
            return False

class Outputter():
    def __init__(self):
        pass


receiver = Receiver()   
current_dir = os.path.dirname(os.path.abspath(__file__)) 


'''Main event loop'''

if receiver.initial_connection() == True:
    pass
else:
    quit()
pdata = receiver.get_data()
if pdata == "file":
    pdata = receiver.get_data(True)
    if pdata != None and len(pdata) > 5:
        print(pdata)
        pass
    else:
        print("The txt file with the instructions is the empty or the file does not exist.")
        quit()
elif pdata == 'help':
    print('')
# print("data=",pdata)
if pdata == "TSI":
    quit()
else:
    pass
if receiver.set_a_plan() == True:
    Planner = Plan(os.path.join(receiver.plan_dir, "Plan_Cooked.json"))
    print("💻 Starting mission!")
    Result, Summary = Planner.TaskRunner()

    instruction = read_key_from_JSON("Prompt_Complication_Report", "prompt_style.json", unpack=True)

    final_rep_info = {
        "plan_human": receiver.Plan_RAW,
        "plan_json": receiver.Plan_Cooked,
        "task_status": Result,
        "steps_report": Summary,
    }
    ai = AI()
    ai_report = ai.ai_process('deep', instruction, json.dumps(final_rep_info, ensure_ascii=False))
    HumanLangReport, JSONreport = split_text(ai_report)
    JSONreport = JSONreport.lstrip("/").lstrip()
    print(HumanLangReport)
    with open(os.path.join(receiver.plan_dir, "Final_Report_JSON.json"), "w") as file:
        file.write(JSONreport)

    with open(os.path.join(receiver.plan_dir, "Final_Report.txt"), "w") as file:
        file.write(HumanLangReport)
    print(f"🧾 JSON Report saved as: {os.path.join(receiver.plan_dir, 'Final_Report_JSON.json')}")
    print(f"📜 Human Report saved as: {os.path.join(receiver.plan_dir, 'Final_Report.txt')}")
    print(f"* You can access those files for further implementation.")
else:
    quit()