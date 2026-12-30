// java-kind: application

package com.example;

public final class ApplicationKind {
    private final String name;
    private final int count;

    public ApplicationKind(String name, int count) {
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
