// java-kind: library

package com.example;

public final class NestedFieldReturn {
    private final String name;
    private final int count;

    public NestedFieldReturn(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return this.name.value;
    }

    public int count() {
        return count;
    }
}
