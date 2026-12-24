// java-kind: library

package com.example;

import java.io.IOException;

public class QualifiedName {
    public void run(String name) throws IOException {
        java.io.FileReader reader = new java.io.FileReader(name);
        try {
            reader.read();
        } finally {
            reader.close();
        }
    }
}
