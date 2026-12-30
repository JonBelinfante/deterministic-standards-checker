// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class ClosedInAnotherMethod {
    public void read(String name) throws IOException {
        FileReader reader = new FileReader(name);
        reader.read();
    }

    public void shut(FileReader reader) throws IOException {
        try {
            reader.read();
        } finally {
            reader.close();
        }
    }
}
