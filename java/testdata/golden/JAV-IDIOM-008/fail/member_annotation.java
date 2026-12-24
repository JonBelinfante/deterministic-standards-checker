// java-kind: library

package com.example;

public final class MemberAnnotation {
    @Nullable
    private final String name;
    private final int count;

    public MemberAnnotation(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }

    @Override
    public String toString() {
        return name;
    }
}
