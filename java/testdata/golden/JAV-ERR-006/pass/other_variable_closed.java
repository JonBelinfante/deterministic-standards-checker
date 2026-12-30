// java-kind: library

package com.example;

import java.io.Closeable;
import java.io.FileReader;
import java.io.IOException;

public class OtherVariableClosed {
    public void run(String name, Closeable other) throws IOException {
        FileReader reader = new FileReader(name);
        try {
            reader.read();
        } finally {
            other.close();
        }
    }
}
