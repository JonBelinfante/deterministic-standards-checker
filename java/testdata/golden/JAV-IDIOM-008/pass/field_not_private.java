// java-kind: library

package com.example;

public final class FieldNotPrivate {
    public final String name;
    private final int count;

    public FieldNotPrivate(String name, int count) {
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
