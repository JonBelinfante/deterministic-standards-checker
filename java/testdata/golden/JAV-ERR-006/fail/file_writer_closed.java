// java-kind: library

package com.example;

import java.io.FileWriter;
import java.io.IOException;

public class FileWriterClosed {
    public void run(String name) throws IOException {
        FileWriter writer = new FileWriter(name);
        try {
            writer.write("text");
        } finally {
            writer.close();
        }
    }
}
