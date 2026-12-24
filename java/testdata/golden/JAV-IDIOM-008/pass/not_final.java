// java-kind: library

package com.example;

public class NotFinal {
    private final String name;
    private final int count;

    public NotFinal(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
