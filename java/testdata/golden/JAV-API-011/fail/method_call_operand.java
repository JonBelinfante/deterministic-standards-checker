// java-kind: library

package com.example;

public class MethodCallOperand {
    public String run(int count) {
        return String.format("user " + getName(), count);
    }

    private String getName() {
        return "abc";
    }
}
