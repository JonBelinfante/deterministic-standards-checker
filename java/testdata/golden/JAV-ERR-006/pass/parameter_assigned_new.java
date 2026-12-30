// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class ParameterAssignedNew {
    public void run(FileReader reader, String name) throws IOException {
        reader = new FileReader(name);
        try {
            reader.read();
        } finally {
            reader.close();
        }
    }
}
