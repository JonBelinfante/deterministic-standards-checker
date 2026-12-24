// java-kind: library

package com.example;

import java.io.IOException;
import java.net.Socket;

public class SocketClosed {
    public void run(String host) throws IOException {
        Socket socket = new Socket(host, 80);
        try {
            socket.getPort();
        } finally {
            socket.close();
        }
    }
}
