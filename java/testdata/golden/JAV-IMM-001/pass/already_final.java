// java-kind: library

package com.example;

public class AlreadyFinal {
    private final int count = 0;
    private final String name;

    public AlreadyFinal(String name) {
        this.name = name;
    }

    public int count() {
        return count;
    }

    public String name() {
        return name;
    }
}
