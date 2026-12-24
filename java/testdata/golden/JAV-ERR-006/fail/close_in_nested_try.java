// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class CloseInNestedTry {
    public void run(String name) throws IOException {
        FileReader reader = new FileReader(name);
        try {
            reader.read();
        } finally {
            try {
                reader.close();
            } catch (IOException e) {
                throw new IllegalStateException("close failed", e);
            }
        }
    }
}
