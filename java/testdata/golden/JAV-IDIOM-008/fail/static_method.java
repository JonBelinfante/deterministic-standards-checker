// java-kind: library

package com.example;

public final class StaticMethod {
    private final String name;
    private final int count;

    public StaticMethod(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public static StaticMethod empty() {
        return new StaticMethod("", 0);
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
