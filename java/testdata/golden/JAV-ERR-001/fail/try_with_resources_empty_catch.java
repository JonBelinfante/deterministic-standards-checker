// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class TryWithResourcesEmptyCatch {
    public void run(String name) {
        try (FileReader reader = new FileReader(name)) {
            reader.read();
        } catch (IOException e) {
        }
    }
}
