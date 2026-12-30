// java-kind: library

package com.example;

public final class ConstructorIfStatement {
    private final String name;
    private final int count;

    public ConstructorIfStatement(String name, int count) {
        this.name = name;
        this.count = count;
        if (count > 0) {
        }
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
