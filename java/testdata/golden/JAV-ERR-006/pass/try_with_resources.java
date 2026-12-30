// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class TryWithResources {
    public void run(String name) throws IOException {
        try (FileReader reader = new FileReader(name)) {
            reader.read();
        }
    }
}
