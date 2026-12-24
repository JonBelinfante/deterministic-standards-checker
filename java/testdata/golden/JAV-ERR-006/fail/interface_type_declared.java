// java-kind: library

package com.example;

import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;

public class InterfaceTypeDeclared {
    public void run(String name) throws IOException {
        InputStream in = new FileInputStream(name);
        try {
            in.read();
        } finally {
            in.close();
        }
    }
}
