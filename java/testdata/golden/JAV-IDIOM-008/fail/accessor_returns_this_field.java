// java-kind: library

package com.example;

public final class AccessorReturnsThisField {
    private final String name;
    private final int count;

    public AccessorReturnsThisField(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return this.name;
    }

    public int count() {
        return this.count;
    }
}
