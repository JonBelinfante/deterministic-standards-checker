// java-kind: library

package com.example;

public final class AccessorCallsItself {
    private final String name;
    private final int count;

    public AccessorCallsItself(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        return this.count();
    }
}
