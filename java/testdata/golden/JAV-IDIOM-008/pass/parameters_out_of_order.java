// java-kind: library

package com.example;

public final class ParametersOutOfOrder {
    private final String name;
    private final int count;

    public ParametersOutOfOrder(int count, String name) {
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
