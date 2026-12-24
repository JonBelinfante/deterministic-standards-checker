// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class TryResourceOneLetter {
    void read(String path) throws IOException {
        try (FileReader r = new FileReader(path)) {
        }
    }
}
