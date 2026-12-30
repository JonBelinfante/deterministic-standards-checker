// java-kind: library

package com.example;

public final class PublicPrivateConstructor {
    private final String name;
    private final int count;

    private PublicPrivateConstructor(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public static PublicPrivateConstructor of(String name, int count) {
        return new PublicPrivateConstructor(name, count);
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
