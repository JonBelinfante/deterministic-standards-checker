// java-kind: library

package com.example;

public final class AccessorWithParameter {
    private final String name;
    private final int count;

    public AccessorWithParameter(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count(int extra) {
        return count;
    }
}
