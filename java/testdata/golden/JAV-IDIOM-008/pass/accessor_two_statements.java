// java-kind: library

package com.example;

public final class AccessorTwoStatements {
    private final String name;
    private final int count;

    public AccessorTwoStatements(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        log();
        return count;
    }
}
