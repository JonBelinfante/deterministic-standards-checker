// java-kind: library

package com.example;

public final class AccessorMissing {
    private final String name;
    private final int count;

    public AccessorMissing(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return name;
    }
}
