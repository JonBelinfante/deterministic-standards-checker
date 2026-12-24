// java-kind: library

package com.example;

public final class AssignmentsOutOfOrder {
    private final String name;
    private final int count;

    public AssignmentsOutOfOrder(String name, int count) {
        this.count = count;
        this.name = name;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
