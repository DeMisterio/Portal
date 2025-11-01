from Main_kernel.SSH_config import ssh_config

client = ssh_config()


class Writer:
    def __init__(self):
        self._ssh = client

    def _ensure_connection(self, host="init"):
        # Establish SSH connection if it is not ready yet
        if not hasattr(self._ssh, "client"):
            if self._ssh.set_connection(host) is not True:
                return False
        return True

    def writer(self, command, host="init"):
        if not self._ensure_connection(host):
            return "", "SSH connection failed"

        stdin, stdout, stderr = self._ssh.client.exec_command(command)
        stdout_data = stdout.read().decode()
        stderr_data = stderr.read().decode()
        # print("DEBUG STDOUT:", stdout_data)
        # print("DEBUG STDERR:", stderr_data)
        if not stderr_data:
            stderr_data = None
        return stdout_data, stderr_data
        
            
