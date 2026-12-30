// java-kind: library

package com.example;

@Deprecated
public final class AnnotatedClass {
    private final String name;
    private final int count;

    public AnnotatedClass(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
