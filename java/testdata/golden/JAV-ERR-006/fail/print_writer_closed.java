// java-kind: library

package com.example;

import java.io.IOException;
import java.io.PrintWriter;

public class PrintWriterClosed {
    public void run(String name) throws IOException {
        PrintWriter writer = new PrintWriter(name);
        try {
            writer.print("text");
        } finally {
            writer.close();
        }
    }
}
