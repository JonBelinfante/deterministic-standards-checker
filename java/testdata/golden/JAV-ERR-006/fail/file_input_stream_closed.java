// java-kind: library

package com.example;

import java.io.FileInputStream;
import java.io.IOException;

public class FileInputStreamClosed {
    public void run(String name) throws IOException {
        FileInputStream in = new FileInputStream(name);
        try {
            in.read();
        } finally {
            in.close();
        }
    }
}
