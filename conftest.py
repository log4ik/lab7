import os
import pytest
from paramiko import SSHClient
from probe import send


@pytest.fixture
def listener():
    target = os.getenv("TARGET", "203.0.113.2")
    with SSHClient() as session:
        session.load_host_keys(os.getenv("HOSTS", ".keys/hosts"))
        session.connect(target, username=os.getenv("SSH_LOGIN"),
                        key_filename=os.getenv("KEY", ".keys/client"),
                        look_for_keys=False, allow_agent=False, timeout=5)
        command = "echo $$; exec iperf3 -s -1 -p 5077 --forceflush"
        _, stream, _ = session.exec_command(command, timeout=5)
        pid = int(stream.readline())
        try:
            if not any("Server listening" in line for line in stream):
                pytest.fail("No listener on 5077")
            print(f"SSH: {target}, listener PID {pid}")
            yield target
        finally:
            if not stream.channel.exit_status_ready():
                _, reply, _ = session.exec_command(f"kill -INT {pid}", timeout=5)
                reply.channel.recv_exit_status()
            stream.channel.close()


@pytest.fixture(params=["tcp", "udp"])
def traffic(listener, request):
    def measure():
        return send(listener, request.param, int(os.getenv("FLOW", 13)),
                    int(os.getenv("PORT", 5077)))
    return measure
