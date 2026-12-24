// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class NotParsed {
    public void run(String name) throws IOException {
        FileReader reader = new FileReader(name);
        try {
            reader.read();
        } finally {
            reader.close();
        }
        return
    }
}
