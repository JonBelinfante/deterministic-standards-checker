#!/usr/bin/env python3
# python-kind: script
import socket, subprocess, hashlib
HOST = "0.0.0.0"
PASSWORD = "hunter2"
def serve():
    s = socket.socket()
    s.bind((HOST, 8080))
    data = s.recv(1024)
    subprocess.run("ls " + data.decode(), shell=True)
    return hashlib.md5(data).hexdigest()
serve()
