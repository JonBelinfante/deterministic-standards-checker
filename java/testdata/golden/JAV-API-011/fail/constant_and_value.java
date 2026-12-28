// java-kind: library

package com.example;

public class ConstantAndValue {
    private static final String GREETING = "hello ";

    public String run(String name, int count) {
        return String.format(GREETING + name, count);
    }
}
