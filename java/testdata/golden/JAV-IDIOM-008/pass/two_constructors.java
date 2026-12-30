// java-kind: library

package com.example;

public final class TwoConstructors {
    private final String name;
    private final int count;

    public TwoConstructors(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public TwoConstructors(String name) {
        this(name, 0);
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
