// java-kind: library

package com.example;

public class DeclaredInLoop {
    void repeat(String part, int times) {
        for (int round = 0; round < times; round++) {
            String line = "";
            line += part;
        }
    }
}
