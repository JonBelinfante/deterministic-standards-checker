// java-kind: library

package com.example;

public final class ConstructorOtherName {
    private final String name;
    private final int count;

    public ConstructorOtherName(String label, int count) {
        this.name = label;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
