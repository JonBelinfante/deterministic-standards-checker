// java-kind: library

package com.example;

public class BuilderAppend {
    String repeat(String part, int times) {
        StringBuilder text = new StringBuilder();
        for (int round = 0; round < times; round++) {
            text.append(part);
        }
        return text.toString();
    }
}
