import paramiko as miko

client = miko.SSHClient()
client.load_system_host_keys()
client.connect("receiverpi.local", username="papapi", password="password")
stdin, stdout, stderr = client.exec_command('whoami')
print(stdout.read().decode())
client.close()
