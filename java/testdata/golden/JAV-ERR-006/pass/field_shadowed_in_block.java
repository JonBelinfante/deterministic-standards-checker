// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;
import java.io.Reader;

public class FieldShadowedInBlock {
    private Reader r;

    public void run(String name) throws IOException {
        try {
            FileReader r = new FileReader(name);
            r.read();
        } finally {
            r.close();
        }
    }
}
