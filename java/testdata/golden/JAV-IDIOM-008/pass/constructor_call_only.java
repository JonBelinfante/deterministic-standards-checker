// java-kind: library

package com.example;

public final class ConstructorCallOnly {
    private final int count;

    public ConstructorCallOnly(int count) {
        init(count);
    }

    public int count() {
        return count;
    }

    private static void init(int value) {
    }
}
