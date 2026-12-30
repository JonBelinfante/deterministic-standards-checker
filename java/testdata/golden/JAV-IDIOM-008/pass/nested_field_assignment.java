// java-kind: library

package com.example;

public final class NestedFieldAssignment {
    private final String name;
    private final int count;

    public NestedFieldAssignment(String name, int count) {
        this.name.value = name;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
