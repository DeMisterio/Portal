import paramiko
from dotenv import load_dotenv
import os
from pathlib import Path

class ssh_config():
    REQUIRED_ENV_VARS = ("UNAME", "PASSWD", "HOST", "EXHOST")

    def __init__(self):  # or the Pi's IP address
        base_dir = Path(__file__).resolve().parent
        env_path = base_dir / ".env"

        if not env_path.exists():
            print(f".env file not found at {env_path}. Creating a new one.")
            env_values = self._prompt_for_env_values({})
            self._write_env_file(env_path, env_values)

        load_dotenv(dotenv_path=env_path)

        missing_vars = [var for var in self.REQUIRED_ENV_VARS if not os.getenv(var)]
        if missing_vars:
            print("Missing environment values for: " + ", ".join(missing_vars))
            current_values = self._collect_env_data(env_path)
            updated_values = self._prompt_for_env_values(current_values, missing_vars)
            self._write_env_file(env_path, updated_values)
            load_dotenv(dotenv_path=env_path, override=True)

        self.username = os.getenv("UNAME")
        self.password = os.getenv("PASSWD")
        self.host = os.getenv("HOST")
        self.exhost = os.getenv("EXHOST")
        # self.username = "denilarsanov"
        # self.password = "raspdenir"
        # self.host = "192.168.1.175"
        # self.exhost = "192.168.1.176"
    def set_connection(self, IP):
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try: 
            # print('Your Password:', self.password)
            # print("Your host:", self.host)
            self.client.connect((self.host if IP == 'init' else self.exhost), username=self.username, password=self.password)
            return True
        except paramiko.AuthenticationException:
            print("❌ Authorisation error: login or password are incorrect.")
        except paramiko.SSHException as e:
            print(f"❌ SSH Error: {e}")
        except Exception as e:
            print(f"❌ Another error: {e}")
        return False
    
    def close(self):
        self.client.close()
        print("🗣️ Connection Closed.")
    def check_ssh_connection(self, IP):
        try:
            self.client.connect((self.host if IP == 'init' else self.exhost), username=self.username, password=self.password)

            stdin, stdout, stderr = self.client.exec_command('echo Connection successful')
            print(stdout.read().decode().strip())

            self.client.close()
            print("✅ Connection provide.")
            return True
        except paramiko.AuthenticationException:
            print("❌ Authorisation error: login or password are incorrect.")
        except paramiko.SSHException as e:
            print(f"❌ SSH Error: {e}")
        except Exception as e:
            print(f"❌ Another error: {e}")
        return False
    def Check_INTERNET_CONNECTION(host='8.8.8.8', port=53, timeout=3):
        try:
            import socket
            socket.setdefaulttimeout(timeout)
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, port))
            return True
        except Exception as e:
            print(f"⚠️ Ошибка проверки соединения: {e}")
            return False
    
    def _collect_env_data(self, env_path):
        values = {}
        if env_path.exists():
            with env_path.open("r") as env_file:
                for line in env_file:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, value = line.split("=", 1)
                    values[key.strip()] = value.strip()
        return values

    def _prompt_for_env_values(self, existing_values, keys=None):
        keys_to_prompt = keys or self.REQUIRED_ENV_VARS
        for key in keys_to_prompt:
            default = existing_values.get(key, "")
            prompt = f"Enter value for {key}"
            prompt = f"{prompt} [{default}]: " if default else f"{prompt}: "
            while True:
                value = input(prompt).strip()
                if value:
                    existing_values[key] = value
                    break
                if default:
                    existing_values[key] = default
                    break
                print("Value cannot be empty.")
        return existing_values

    def _write_env_file(self, env_path, values):
        env_path.parent.mkdir(parents=True, exist_ok=True)
        with env_path.open("w") as env_file:
            for key, value in values.items():
                env_file.write(f"{key}={value}\n")
        print(f".env file stored at {env_path}.")

