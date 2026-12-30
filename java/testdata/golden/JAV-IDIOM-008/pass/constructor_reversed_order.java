// java-kind: library

package com.example;

public final class ConstructorReversedOrder {
    private final String name;
    private final int count;

    public ConstructorReversedOrder(int count, String name) {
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
