// java-kind: library

package com.example;

public final class HasExtends extends Base {
    private final String name;
    private final int count;

    public HasExtends(String name, int count) {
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
