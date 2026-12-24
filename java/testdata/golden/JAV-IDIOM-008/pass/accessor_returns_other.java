// java-kind: library

package com.example;

public final class AccessorReturnsOther {
    private final String name;
    private final int count;

    public AccessorReturnsOther(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return name.trim();
    }

    public int count() {
        return count;
    }
}
