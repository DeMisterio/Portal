<file name=0 path=/Users/denilarsanov/Desktop/Portal/README.md>⚡️ **Portal — Manage your SSH devices with conversational AI**

🚀 **Meet Portal**  
Portal is a modular AI agent that turns your natural language requests into real SSH actions. Just tell it: “Update packages on my Raspberry Pi, check files in the directory, and confirm uptime,” — and Portal will plan the steps, carefully execute them over SSH, and return both a human-readable report and structured logs.

⸻

🧠 **How does it work?**  
- **User request** — entered manually or loaded from the `/Custom_Instructions/` folder  
- **Plan Crafter** creates a text mission plan and JSON instructions  
- **Interpreter** sequentially executes each step via Paramiko, consulting AI to verify results  
- **Reporters** turn raw data into a coherent story and machine-readable log  
- **Mission archive** saves the entire history in a timestamped folder

⸻

🧩 **System Architecture**

1️⃣ **Plan Crafter**  
`Action_Planner/Planner_Kernel.py`  
Uses the AI core to turn a free-form request into a clear structured plan. Two prompt templates (`Plan_Create_Instruction` and `Plan_Convert_Instruction`) from `prompt_style.json` guide the model.

Example snippet of a plan:
```json
{
  "id": 3,
  "aim": "Check free disk space",
  "cmd": "df -h /",
  "expected_end": "Filesystem",
  "on_error": "retry"
}
```
Each run creates a folder named like `2025-11-01_15-43-21_PlanSteck/` and saves:  
- `Plan_RAW.txt` — the raw plan text from the model  
- `Plan_Cooked.json` — JSON instructions for the executor

⸻

2️⃣ **Interpreter**  
`Performer/Clock_holder/Interpreter.py`  
Reads `Plan_Cooked.json`, sequentially performs checks, steps, and post-checks, evaluating results with AI.

Key features:  
- Sets up SSH sessions via `WriteEngine.Writer`  
- Executes commands using `exec_command`  
- Compares actual and expected output using semantic similarity models (`sentence-transformers`)  
- Calls AI to verify success and handle unexpected situations

Typical console output:
```
🖖🏽 Creating a plan for your request
🔄 Converting the plan
💻 Launching the mission!
🔹 [INFO] 🔍 📂 Checking the device before starting the task...
🚀 [ACTION] 🐋 ✳️ Starting execution!
🤖 [AGENT] Analyzing task results...
✅ [SUCCESS] Output contains expected data, proceeding to the next step...
🔹 [INFO] ✨ ♻️ Performing final checks...
```

⸻

3️⃣ **Force Majeure Agent**  
Built into the interpreter. If results don't match expectations, it triggers an AI evaluation (`Task_ForseMajor_Report`), which can:  
- Retry the command  
- Change future steps (`new_future_steps`)  
- Abort the mission with an explanation  
All decisions and changes are recorded in `Plan_Cooked.json` and included in the final report.

⸻

4️⃣ **AI Kernel**  
`Main_kernel/AI_Kernel.py`  
Centralizes access to OpenAI. On import, checks for `Main_kernel/.env`, prompts for `OPENAI_API_KEY` if needed, and caches the key. Both planner and interpreter use it as follows:
```python
from Main_kernel.AI_Kernel import AI
ai = AI()
ai.ai_process(model_tier, instruction, payload)
```

⸻

5️⃣ **SSH Kernel**  
`Main_kernel/SSH_config.py`  
Loads `UNAME`, `PASSWD`, `HOST`, `EXHOST` from `Main_kernel/.env`. If the file is missing or incomplete, it interactively prompts for data and saves it back.

⸻

6️⃣ **Write Engine**  
`Performer/Write/WriteEngine.py`  
A lightweight wrapper over Paramiko for executing commands and returning text `(stdout, stderr)` to the interpreter. Uses the SSH client from the kernel.

⸻

7️⃣ **Mission Output — Main Operator**  
`Key_operator.py`  
Entry point that ties all components together:  
- Requests the mission (manual input or from `Custom_Instructions/`)  
- Runs the planner, executor, and reporters  
- Uses templates from `PromptInst_holder` to format success or error explanations  
- Splits the final AI response (`HumanLangReport /// Final_Report_JSON`) and saves:  
  - `Final_Report.json` — human-readable narrative  
  - `Final_Report_JSON.json` — structured data for automation

⸻

📘 **Example Mission — Update Packages and Check Kernel**
```
$ python3 Key_operator.py
Enter operation description: Update packages on my Raspberry Pi and confirm the kernel version.
🖖🏽 Creating a plan for your request
🔄 Converting the plan
💻 Launching the mission!
🔹 [INFO] 🔍 📂 Checking the device before starting the task...
✅ [SUCCESS] Device is reachable via SSH, continuing...
🚀 [ACTION] 🐋 ✳️ Starting execution!
🤖 [AGENT] Analyzing task results...
✅ [SUCCESS] apt-get upgrade reports “0 upgraded, 0 newly installed”.
🔹 [INFO] ✨ ♻️ Performing final checks...
🤖 [AGENT] Analyzing task results...
✅ [SUCCESS] `uname -r` matches the expected pattern.
🧾 JSON report saved to: 2025-11-01_15-43-21_PlanSteck/Final_Report_JSON.json  
📜 Human-readable report saved to: 2025-11-01_15-43-21_PlanSteck/Final_Report.json
```

📜 Excerpt from the final report:
```json
{
  "task_status": "SUCCESS",
  "steps_report": [
    {
      "id": 2,
      "initial_aim": "Update packages",
      "stdout": "Reading package lists...\n0 upgraded",
      "success": "successed",
      "reasons": "Output contains expected data, proceeding to the next step..."
    },
    {
      "id": 4,
      "initial_aim": "Confirm kernel version",
      "stdout": "6.6.31-v8+",
      "success": "successed",
      "reasons": "`uname -r` matches the desired pattern"
    }
  ]
}
```

🧠 Final Summary:  
**Pre-checks:** Initially, the environment was verified to ensure that the SSH connection to the Raspberry Pi was active and stable. All necessary tools and commands required for the mission were confirmed to be available on the device, providing a reliable foundation for the upcoming operations.  

**Main steps:** The mission proceeded with updating the package lists and applying any available upgrades. The command output indicated that no packages required upgrading, confirming the system was already up to date. Following this, the kernel version was retrieved and analyzed. The output matched the expected version pattern, validating that the system kernel is current and correctly configured.  

**Post-checks:** Final verification steps confirmed the successful execution of all commands without errors or unexpected results. The device state remains consistent and stable after the operations, with no need for retries or corrective actions. The overall mission was completed without any issues.  

The main goal was successfully completed.

⸻

📂 **Directory Structure**

| Path | Description |
| --- | --- |
| `Key_operator.py` | Entry point, manages missions |
| `Main_kernel/AI_Kernel.py` | Interface to OpenAI and `.env` loading |
| `Main_kernel/SSH_config.py` | Loads SSH credentials and Paramiko client |
| `Action_Planner/Planner_Kernel.py` | Plan generation and conversion |
| `Performer/Clock_holder/Interpreter.py` | Step execution with AI checks |
| `Performer/Write/WriteEngine.py` | SSH command execution |
| `Custom_Instructions/` | User missions (auto-selects latest file) |
| `PromptInst_holder/` | Prompt templates for planner, checks, and reports |
| `AI_Models/` | SentenceTransformer models (e.g., MiniLM) |
| `*_PlanSteck/` | Mission archive with plans and final reports |
| `Main_kernel/.env` | Stores API key and SSH credentials |

⸻

🔐 **Important Security Notes**  
- Automatic privilege escalation (sudo) is NOT applied  
- The `.env` file is created next to the kernels; it's recommended to set permissions with `chmod 600 Main_kernel/.env` for protection  
- API keys and SSH credentials never leave your local machine  
- Sensitive data (e.g., private keys) is automatically masked by templates before reports

⸻

🧭 **Installation Guide**

**Step 1 — Install dependencies**  
Requires Python ≥ 3.8.
```
pip install -r requirements.txt
```

**Step 2 — Environment setup**  
Run the entry point once — it will prompt you for:  
- `OPENAI_API_KEY` — your OpenAI key (`https://platform.openai.com/api-keys`)  
- `UNAME` / `PASSWD` — SSH credentials  
- `HOST` — primary device IP  
- `EXHOST` — additional IP (enter `None` if unused)  

The data will be saved in `Main_kernel/.env` for reuse.

**Step 3 — Run Portal**
```
python3 Key_operator.py
```
Choose whether to enter a mission manually or load from a `.txt/.json/.prompt` file in `Custom_Instructions/` by entering `file`.

⸻

🧮 **Core Design Principles**  
- **Idempotency** — repeated runs won't break device state with safe commands  
- **Transparency** — every AI decision is logged in `Final_Report_JSON.json`  
- **Adaptivity** — force majeure logic rewrites the plan on errors  
- **Locality** — keys and logs stay only on your machine  
- **Modularity** — planner, executor, and reporters are easily replaceable

⸻

🧠 **Summary**  
Portal turns SSH automation into an engaging dialogue. It plans, executes, verifies, and narrates every mission so you always know what happened on your device. Just set your goal, trust the agents, and get a full report from the plan folder.
</file>
