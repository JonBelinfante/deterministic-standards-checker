// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class ConstructorMethod {
    public ConstructorMethod(String name) throws IOException {
        FileReader reader = new FileReader(name);
        try {
            reader.read();
        } finally {
            reader.close();
        }
    }
}
