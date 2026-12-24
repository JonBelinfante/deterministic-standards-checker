// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class VarDeclaration {
    public void run(String name) throws IOException {
        var reader = new FileReader(name);
        try {
            reader.read();
        } finally {
            reader.close();
        }
    }
}
