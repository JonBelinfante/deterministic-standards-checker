// java-kind: library

package com.example;

import java.io.*;

public class WildcardImport {
    public void run(String name) throws IOException {
        FileReader reader = new FileReader(name);
        try {
            reader.read();
        } finally {
            reader.close();
        }
    }
}
