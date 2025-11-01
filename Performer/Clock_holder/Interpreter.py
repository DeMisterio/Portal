from Main_kernel.SSH_config import ssh_config
from Performer.Write.WriteEngine import Writer
from Main_kernel.AI_Kernel import AI
from Action_Planner.Planner_Kernel import Action
import time
import os
import json
from sentence_transformers import SentenceTransformer, util
import asyncio
import threading
from functools import lru_cache
# Загружаем готовую модель (лёгкая и точная)
model = SentenceTransformer('all-MiniLM-L6-v2')
perform = Writer()
ssh_tool = ssh_config()

'''


emb1 = model.encode(sent1, convert_to_tensor=True)
emb2 = model.encode(sent2, convert_to_tensor=True)

similarity = util.cos_sim(emb1, emb2)
print(float(similarity))


ForceMajor output
{
  "status": "expected",
  "reason": "error is consistent with aim and will be resolved by future steps",
  "changes": "not_needed",
  "new_future_steps": [],
  "aim_of_changes": "As the error will be resolved by the next step, i will not change the plan."
}

'''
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
    

def plan_unpack_engine(PlannID):
    #Firstly i am going to open the file
    try:
        with open(os.path.join(PlannID, "Plan_Cooked.json"), "w") as f:
            AllPlan = f.read()
    except FileExistsError:
        return "NPTC"

class Plan():
    def __init__(self, PlanID, Currect_Task=None):
        #Initialization of plan sequential elements
        self.PlanID = PlanID
        self.goal = read_key_from_JSON("goal",PlanID)
        self.meta = read_key_from_JSON("metadata", PlanID)
        self.prechecks = read_key_from_JSON("prechecks", PlanID)
        self.steps = read_key_from_JSON("steps", PlanID)
        self.postchecks = read_key_from_JSON("postchecks", PlanID)
        self.rollback = read_key_from_JSON("rollback", PlanID)
        self.limits = read_key_from_JSON("limits", PlanID)
        self.logging = read_key_from_JSON("logging", PlanID)
        self.Current_Task = Currect_Task
    def comparison(self, current, expected_embedding):
        emb_current = model.encode(current, convert_to_tensor=True)
        similarity = util.cos_sim(emb_current, expected_embedding)
        return float(similarity)
    def _normalize_ai_response(self, response):
        if isinstance(response, dict):
            parsed = response
        elif isinstance(response, str):
            response = response.strip()
            try:
                parsed = json.loads(response)
            except json.JSONDecodeError:
                parsed = {
                    "status": "unexpected",
                    "reason": response,
                }
        else:
            parsed = {
                "status": "unexpected",
                "reason": f"Unsupported response type: {type(response).__name__}",
            }

        parsed.setdefault("status", "unexpected")
        parsed.setdefault("reason", "Нет пояснения от агента.")
        parsed.setdefault("changes", "not_needed")
        parsed.setdefault("new_future_steps", [])
        parsed.setdefault("aim_of_changes", None)
        return parsed
    def TaskRunner(self):
        # print("* Checking the connecion...")
        # if ssh_config.Check_INTERNET_CONNECTION() == False:
        #     print("no internet connection found.")
        #     return
        # if ssh_tool.check_ssh_connection(IP="init") != True:
        #     time.sleep(1)
        #     print('Connection corrupted, trying to reconnect...')
        #     if ssh_config.set_connection(IP="extra") == False:
        #         print("Connection fell 👽 Trying to reconnect 🎼")
        #         ssh_config.client.close()
        #         delay_time = time.time()
        #         start = time.time()  # запоминаем момент старта
        #         Host = "init"
        #         while time.time() - start < 10:
        #             try:
        #                 ssh_config.set_connection(IP=Host)
        #             except:
        #                 pass
        #             time.sleep(2)
        #             if ssh_config.set_connection(IP=Host) == False:
        #                 pass
        #             else:
        #                 break
        #             if Host == 'init':
        #                 Host = "extr"
        #             else:
        #                 Host == "init"
        #     else:
        #         ssh_config.set_connection(IP="extra")
        #         Host = "extra"
        # else:
        #     print("🛰️ Connection estabilished!")
        #     Host = "init"
        # channel = ssh_config.client.invoke_shell()
        # channel.settimeout(0.0)
        # def reader():
        #     while True:
        #         if channel.recv_ready():
        #             data = channel.recv(4096).decode("utf-8", errors="ignore")
        #             print(data, end="")
        #         time.sleep(0.05)
        ai_helper = AI()
        
        def implementer():
            global operation_summary
            operation_summary = list()
            for Operation in [self.prechecks, self.steps, self.postchecks]:
                if Operation is not None:
                    if Operation == self.prechecks:
                        Operation_type = 'prechecks'
                        print("🔹 [INFO] 🔍 📂 I will now check the device before implementing the task...")
                    elif Operation == self.postchecks:
                        Operation_type = "postchecks"
                        print("🔹 [INFO] ✨ ♻️ Lemme make a few checks for final piece...")
                    elif Operation == self.steps:
                        Operation_type = 'steps'
                        print("🚀 [ACTION] 🐋 ✳️ Implementing has been started!")
                    # threading.Thread(target=reader, daemon=True).start()
                    def ForceMajorDecision(reportF, changesReport=False):
                        def as_tuple(status_value, change_reason=None, reason_text=None):
                            return (status_value, change_reason, reason_text)
                        if reportF['status'] == 'expected':
                                print(f"✅ [SUCCESS] {reportF['reason']} I will continue working...")
                                if reportF['changes'] != 'not_needed':
                                    self.steps = reportF["new_future_steps"]
                                    print(f"🚀 [ACTION] {reportF['aim_of_changes']}")
                                    plan_editor = Action(self.PlanID)
                                    plan_editor.Plan_Changer('steps', self.steps)
                                    return as_tuple("go", reportF['aim_of_changes'], reportF['reason'])
                                print(f"✅ [SUCCESS] {reportF['reason']}")
                                return as_tuple("go", None, reportF['reason'])
                        elif reportF['status'] == 'unexpected':
                                if reportF['changes'] != 'not_needed':
                                    self.steps = reportF["new_future_steps"]
                                    print(f"🚀 [ACTION] {reportF['aim_of_changes']}")
                                    plan_editor = Action(self.PlanID)
                                    plan_editor.Plan_Changer('steps', self.steps)
                                    return as_tuple("go", reportF['aim_of_changes'], reportF['reason'])
                                print(f"⚠️ [WARNING] {reportF['reason']}")
                                return as_tuple("go", reportF.get('aim_of_changes'), reportF['reason'])
                        elif reportF['status'] == 'interrupt':
                            print(f"❌ [ERROR] {reportF['reason']} {taskAim} - Is impossible. I am so sorry")
                            return as_tuple("UNS", reportF['aim_of_changes'], reportF['reason'])
                        else:
                            print('❌ [ERROR] Unexpected AI error, sorry, continuing is impossible')
                            return as_tuple("UNS", reportF.get('aim_of_changes'), reportF.get('reason', 'AI troubled in determining next solution.'))

                    def Agent_dept(taskExpEndF, stoutF, taskAimF, Current_TaskF, stderrF, taskF, stepsF):
                        report_patch = dict()
                        report_patch["expected_end"] = taskExpEndF
                        report_patch["stdout"] = stoutF
                        report_patch["aim"] = taskAimF
                        report_patch["command"] = Current_TaskF
                        if tragedy != True:
                            print("🤖 [AGENT] Reasoning about task completion...")
                            response = ai_helper.ai_process('turbo', read_key_from_JSON("Tasl_Complete_Report", "prompt_style.json", unpack=True), report_patch)
                            return self._normalize_ai_response(response)
                        else:
                            report_patch["stdout"] = stoutF
                            report_patch['error'] = stderrF
                            report_patch['current_step'] = taskF
                            report_patch['future_steps'] = stepsF
                            print("🤖 [AGENT] Handling ForceMajor situation...")
                            response = ai_helper.ai_process('deep', read_key_from_JSON("Task_ForseMajor_Report", "prompt_style.json", unpack=True), report_patch)
                            return self._normalize_ai_response(response)

                    def task_summary(taskIDF, taskAimF, stdoutF, success, change_reason, reason, stderrF=None):
                        step_report = dict()
                        step_report["id"] = taskIDF
                        step_report["initial_aim"] = taskAimF
                        step_report["stdout"] = stdoutF or ""
                        step_report["stderr"] = stderrF or ""
                        step_report["result"] = (stdoutF or "").strip()
                        step_report["success"] = success
                        step_report["reasons"] = reason
                        step_report["changes"] = change_reason
                        operation_summary.append({
                            "phase": Operation_type,
                            **step_report
                        })

                    for task in Operation:
                        tragedy = False
                        TaskDetail = task
                        taskID = TaskDetail['id']
                        taskAim = TaskDetail['aim']
                        taskCheck = TaskDetail['check']
                        self.Current_Task = TaskDetail['cmd']
                        taskExpEnd = TaskDetail["expected_end"]
                        on_error = TaskDetail['on_error']
                        print(f"🚀 [ACTION] Я пытаюсь {taskAim}")
                        embtaskExpEnd = model.encode(taskExpEnd, convert_to_tensor=True)
                        stout, stderr = perform.writer(self.Current_Task)
                        Cstat = self.comparison(stout, embtaskExpEnd)
                        if stderr is not None and len(stderr) >= 3:
                            tragedy = True
                        if Cstat >= 0.91:
                            print("✅ [SUCCESS] Task completed with high confidence.")
                            task_summary(taskID, taskAim, stout, 'successed', None, None, stderr)
                            continue
                        else:
                            report = Agent_dept(taskExpEnd, stout, taskAim, self.Current_Task, stderr, task, self.steps)
                            # Now I will analyse Agent's report
                            if tragedy != True:
                                if report["status"] == "uncertain":
                                    print(f"⚠️ [WARNING] {report['reason']}: I will initialize the check")
                                    stout, stderr = perform.writer(taskCheck)
                                    if stderr is not None and len(stderr) >= 3:
                                        tragedy = True
                                    Cstat = self.comparison(stout, embtaskExpEnd)
                                    if Cstat >= 0.65:
                                        print("✅ [SUCCESS] Task check passed after uncertainty.")
                                        task_summary(taskID, taskAim, stout, 'successed', None, None, stderr)
                                        continue
                                    else:
                                        next_action, Any_Change_Reason, Reason = ForceMajorDecision(report, True)
                                        if next_action == "go":
                                            print("✅ [SUCCESS] The checking has shown success.")
                                            task_summary(taskID, taskAim, stout, 'successed: the checking has shown success.', Any_Change_Reason,  Reason, stderr)
                                            continue
                                        elif next_action == "UNS":
                                            print(f"❌ [ERROR] Task failed as {Any_Change_Reason}. Reason: {Reason}")
                                            task_summary(taskID, taskAim, stout, f'failed as {Any_Change_Reason}', None, Reason, stderr)
                                            return 'UNS', operation_summary

                                elif report["status"] == 'success':
                                    if report.get("confidence", 1) <= 0.5:
                                        embtaskExpEnd = model.encode(taskExpEnd, convert_to_tensor=True)
                                        stout, stderr = perform.writer(taskCheck)
                                        Cstat = self.comparison(stout, embtaskExpEnd)
                                        if Cstat >= 0.7:
                                            print("✅ [SUCCESS] Task check passed after low confidence.")
                                            task_summary(taskID, taskAim, stout, 'successed: the checking has shown success.', None, None, stderr)
                                            continue
                                        else:
                                            print("⚠️ [WARNING] Task likely succeeded (low confidence).")
                                            task_summary(taskID, taskAim, stout, 'successed: likely', None, None, stderr)
                                            continue
                                    # Make the taskCheck    
                                    print(f"✅ [SUCCESS] {report['reason']}, going to the next step...")
                                    task_summary(taskID, taskAim, stout, 'successed', None, None, stderr)
                                    continue
                                elif report['status'] == 'not_met':
                                    next_action, Any_Change_Reason, Reason = ForceMajorDecision(report, True)
                                    if next_action == "go":
                                        print("✅ [SUCCESS] Proceeding after not_met status.")
                                        task_summary(taskID, taskAim, stout, 'successed', Any_Change_Reason, Reason, stderr)
                                        continue
                                    elif next_action == "UNS":
                                        print(f"❌ [ERROR] Task failed. Reason: {Reason}")
                                        task_summary(taskID, taskAim, stout, 'failed', None, Reason, stderr)
                                        return 'UNS', operation_summary
                            else:
                                next_action, Any_Change_Reason, Reason = ForceMajorDecision(report, True)
                                if next_action == "go":
                                    print("✅ [SUCCESS] Proceeding after ForceMajorDecision.")
                                    task_summary(taskID, taskAim, stout, 'successed', Any_Change_Reason, Reason, stderr)
                                    continue
                                elif next_action == "UNS":
                                    print(f"❌ [ERROR] Task failed after ForceMajorDecision. Reason: {Reason}")
                                    task_summary(taskID, taskAim, stout, 'successed', Any_Change_Reason, Reason, stderr)
                                    return 'UNS', operation_summary

            return 'S', operation_summary
        return implementer()

                
                        

                                    
 
                        




                










    
