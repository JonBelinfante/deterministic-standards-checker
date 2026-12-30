// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class CloseThroughMethodCall {
    public void run(String name) throws IOException {
        FileReader reader = new FileReader(name);
        try {
            reader.read();
        } finally {
            current().close();
        }
    }

    private FileReader current() {
        return null;
    }
}
