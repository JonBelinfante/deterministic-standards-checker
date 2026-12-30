// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class LaterAssignment {
    public void run(String name) throws IOException {
        FileReader reader = null;
        try {
            reader = new FileReader(name);
            reader.read();
        } finally {
            reader.close();
        }
    }
}
