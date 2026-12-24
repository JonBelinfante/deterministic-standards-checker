// java-kind: library

package com.example;

import java.io.IOException;
import java.net.ServerSocket;

public class ServerSocketClosed {
    public void run(int port) throws IOException {
        ServerSocket server = new ServerSocket(port);
        try {
            server.isBound();
        } finally {
            server.close();
        }
    }
}
