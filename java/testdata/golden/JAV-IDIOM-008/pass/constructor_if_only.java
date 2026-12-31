// java-kind: library

package com.example;

public final class ConstructorIfOnly {
    private final int count;

    public ConstructorIfOnly(int count) {
        if (count > 0) {
            this.count = count;
        }
    }

    public int count() {
        return count;
    }
}
