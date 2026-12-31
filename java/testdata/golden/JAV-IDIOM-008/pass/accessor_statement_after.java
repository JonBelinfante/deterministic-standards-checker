// java-kind: library

package com.example;

public final class AccessorStatementAfter {
    private final String name;

    public AccessorStatementAfter(String name) {
        this.name = name;
    }

    public String name() {
        return name;
        System.gc();
    }
}
