// java-kind: library

package com.example;

import java.io.FileNotFoundException;
import java.io.PrintStream;

public class PrintStreamClosed {
    public void run(String name) throws FileNotFoundException {
        PrintStream stream = new PrintStream(name);
        try {
            stream.print("text");
        } finally {
            stream.close();
        }
    }
}
