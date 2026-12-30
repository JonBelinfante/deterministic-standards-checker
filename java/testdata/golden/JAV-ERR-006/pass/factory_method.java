// java-kind: library

package com.example;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;

public class FactoryMethod {
    public void run(Path path) throws IOException {
        InputStream in = Files.newInputStream(path);
        try {
            in.read();
        } finally {
            in.close();
        }
    }
}
