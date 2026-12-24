// java-kind: library

package com.example;

import java.io.FileOutputStream;
import java.io.IOException;

public class FileOutputStreamClosed {
    public void run(String name) throws IOException {
        FileOutputStream out = new FileOutputStream(name);
        try {
            out.write(1);
        } finally {
            out.close();
        }
    }
}
