// java-kind: library

package com.example;

public final class ConstructorTransforms {
    private final String name;
    private final int count;

    public ConstructorTransforms(String name, int count) {
        this.name = name.trim();
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
