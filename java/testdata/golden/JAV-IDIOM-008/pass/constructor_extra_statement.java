// java-kind: library

package com.example;

public final class ConstructorExtraStatement {
    private final String name;
    private final int count;

    public ConstructorExtraStatement(String name, int count) {
        Objects.requireNonNull(name);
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
