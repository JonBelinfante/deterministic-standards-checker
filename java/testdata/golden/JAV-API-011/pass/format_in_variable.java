// java-kind: library

package com.example;

public class FormatInVariable {
    public String run(String name, int count) {
        String pattern = "user " + name;
        return String.format(pattern, count);
    }
}
