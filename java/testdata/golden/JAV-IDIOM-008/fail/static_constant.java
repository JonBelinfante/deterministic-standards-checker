// java-kind: library

package com.example;

public final class StaticConstant {
    private static final int LIMIT = 3;

    private final String name;
    private final int count;

    public StaticConstant(String name, int count) {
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
