// java-kind: library

package com.example;

import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;

public class TwoVariables {
    public void run(String name) throws IOException {
        FileReader file = new FileReader(name);
        BufferedReader buffered = new BufferedReader(file);
        try {
            buffered.read();
        } finally {
            buffered.close();
            file.close();
        }
    }
}
