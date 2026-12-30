// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class ParameterClosed {
    public void run(FileReader reader) throws IOException {
        try {
            reader.read();
        } finally {
            reader.close();
        }
    }
}
