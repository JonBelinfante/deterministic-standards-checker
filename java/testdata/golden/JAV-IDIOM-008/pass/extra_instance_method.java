// java-kind: library

package com.example;

public final class ExtraInstanceMethod {
    private final String name;
    private final int count;

    public ExtraInstanceMethod(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }

    public int length() {
        return name.length();
    }
}
