// java-kind: library

package com.example;

public final class FieldNotFinal {
    private final String name;
    private int count;

    public FieldNotFinal(String name, int count) {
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
