// java-kind: library

package com.example;

public final class EqualsHashCodeToString {
    private final String name;
    private final int count;

    public EqualsHashCodeToString(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }

    public boolean equals(Object other) {
        return other == this;
    }

    public int hashCode() {
        return count;
    }

    public String toString() {
        return name;
    }
}
