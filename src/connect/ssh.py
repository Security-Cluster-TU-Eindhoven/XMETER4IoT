from .connect import Connect
from ..decorators import register_connection
from paramiko import SSHClient, AutoAddPolicy
from scp import SCPClient
import shlex
import os

@register_connection("ssh")
class ConnectSSH(Connect):
    def __init__(self, config, device_id):
        super().__init__(device_id)
        if config['type'].lower() != 'ssh':
            raise ValueError("Invalid connection type. This class can only initialise SSH.")
        self.host = config['host']
        self.port = config['port']
        self.username = config['username']
        self.password = config['password']

    def run(self, command):
        self._connect()
        (stdin, stdout, stderr) = self.client.exec_command(command)
        # Wait for the command to complete
        stdout.channel.recv_exit_status()
        
        stdout_bytes = stdout.read()
        stderr_bytes = stderr.read()
        stdout.channel.close()
        self._disconnect()
        return stdout_bytes.decode('utf-8') + "\n==============================================\n" + stderr_bytes.decode('utf-8')

    def copy_to(self, data_key, data, is_file, is_dir=True):
        self._connect()
        if is_file:
            # scp the file to the device
            with SCPClient(self.client.get_transport()) as scp:
                remote_path = f'/tmp/{data_key}' if is_dir else f'/tmp/{data_key}'
                scp.put(data, remote_path, recursive=is_dir)
        else:
            # Write the data to stdin using echo and an SSH connection
            command = f'echo {shlex.quote(str(data))} > /tmp/{data_key}'
            self.client.exec_command(command)
        self._disconnect()

    def copy_from(self, data_key):
        self._connect()
        # Retrieve the file from the device using SCP
        try:
            with SCPClient(self.client.get_transport()) as scp:
                scp.get(f'/tmp/{data_key}', f'{data_key}')
        except Exception as e:
            self._disconnect()
            return ""
        self._disconnect()
        with open(f'{data_key}', 'r') as file:
            output = file.read()
        os.remove(f'{data_key}')
        return output
    
    def cleanup(self, data_key):
        self._connect()
        self.client.exec_command(f'rm -rf /tmp/{data_key}')
        self._disconnect()

    def _connect(self):
        self.client = SSHClient()
        self.client.set_missing_host_key_policy(AutoAddPolicy())
        self.client.connect(
            hostname=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            timeout=10,
            look_for_keys=False,
            allow_agent=False,
        )
    
    def _disconnect(self):
        self.client.close()
        self.client = None