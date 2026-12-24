// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class FieldNotLocal {
    private FileReader reader;

    public void run(String name) throws IOException {
        reader = new FileReader(name);
        try {
            reader.read();
        } finally {
            reader.close();
        }
    }
}
