// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class ClosedWithoutFinally {
    public void run(String name) throws IOException {
        FileReader reader = new FileReader(name);
        reader.read();
        reader.close();
    }
}
