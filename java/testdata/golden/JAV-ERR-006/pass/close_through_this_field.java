// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class CloseThroughThisField {
    private FileReader in;

    public void run(String name) throws IOException {
        FileReader in = new FileReader(name);
        try {
            in.read();
        } finally {
            this.in.close();
        }
    }
}
