// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class DeclaratorWithoutInitialiser {
    public void run(String name) throws IOException {
        FileReader reader;
        reader = new FileReader(name);
        try {
            reader.read();
        } finally {
            reader.close();
        }
    }
}
