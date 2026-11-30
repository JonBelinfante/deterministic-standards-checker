# python-kind: library
import socket


def func(a, b, name, path):
    return socket.create_connection(a, timeout=5)
