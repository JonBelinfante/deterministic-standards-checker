// java-kind: library

package com.example;

public final class ConstructorMissesField {
    private final String name;
    private final int count;

    public ConstructorMissesField(String name) {
        this.name = name;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
