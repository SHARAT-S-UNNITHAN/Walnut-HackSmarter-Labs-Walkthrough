import paramiko, sys
host=sys.argv[1]; user=sys.argv[2]; pw=sys.argv[3]
c=paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
try:
    c.connect(host, username=user, password=pw, timeout=15, look_for_keys=False, allow_agent=False)
    print("LOGIN OK")
    for cmd in ['id; hostname; whoami', 'pwd; ls -la ~']:
        i,o,e=c.exec_command(cmd); print('$',cmd); print(o.read().decode(errors='replace')); print(e.read().decode(errors='replace'))
except Exception as ex:
    print("LOGIN FAILED:", type(ex).__name__, ex)
finally:
    c.close()
