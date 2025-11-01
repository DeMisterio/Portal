import json
import openai
import os
from functools import lru_cache

from Main_kernel.AI_Kernel import AI

ai = AI()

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

def safe_load_json(filepath):
    try:
        with open(filepath, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, FileNotFoundError) as e:
        print(f"⚠️ Ошибка загрузки JSON: {e}")
        # Файл битый или пустой — пересоздаем дефолтный конфиг
        config = {"Debug": False}
        with open(filepath, "w") as file:
            json.dump(config, file, indent=4)
        return config

def read_key_from_JSON(key, filename, unpack=False):
    try:
        with open(filename, "r", encoding="utf-8") as fp:
            if unpack:
                return fp.read()
            config = json.load(fp)
        value = config.get(key, None)
        if value is None:
            return None
        if isinstance(value, str):
            json_dir = os.path.dirname(os.path.abspath(filename))
            candidates = []
            if os.path.isabs(value):
                candidates.append(value)
            else:
                search_roots = [
                    json_dir,
                    MODULE_DIR,
                    PROJECT_ROOT,
                    os.getcwd(),
                    os.path.join(PROJECT_ROOT, "PromptInst_holder"),
                ]
                for root in search_roots:
                    if root:
                        candidates.append(os.path.join(root, value))
                candidates.append(value)
            file_text = _try_read_file(candidates)
            if file_text is None:
                discovered = _discover_project_file(value)
                if discovered:
                    file_text = _try_read_file([discovered])
            if file_text is not None:
                return file_text  
            return value
        return value     
    except (FileNotFoundError, json.JSONDecodeError):
        return None

def JSON_config_changer(parameter, Plan, value):
    try:
        with open(Plan, "r") as file:
            config = safe_load_json(Plan)
            config[parameter] = value
        with open(Plan, "w") as file:
            json.dump(config, file, indent=4)
    except Exception as e:
        print(f"⚠️ Ошибка изменения JSON: {e}")

class Action:
    def __init__(self, current_plan):
        self.current_plan =current_plan
        

    def Plan_Crafter(self, prompt):
        instruction = read_key_from_JSON("Plan_Create_Instruction", "prompt_style.json", unpack=False)
        if instruction is None:
            raise ValueError("Missing Plan_Create_Instruction (file or text) in prompt_style.json")
        return ai.ai_process("deep", instruction, prompt)

    def Plan_Converter(self, plan):
        instruction = read_key_from_JSON("Plan_Convert_Instruction", "prompt_style.json", unpack=False)
        if instruction is None:
            raise ValueError("Missing Plan_Convert_Instruction (file or text) in prompt_style.json")
        return ai.ai_process("middle", instruction, plan)
    
    def Plan_Changer(self, Ppaarameter, new_steps):
        JSON_config_changer(Ppaarameter, self.current_plan, new_steps,)


