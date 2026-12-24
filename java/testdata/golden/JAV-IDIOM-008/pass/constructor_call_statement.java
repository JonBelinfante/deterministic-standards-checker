// java-kind: library

package com.example;

public final class ConstructorCallStatement {
    private final String name;
    private final int count;

    public ConstructorCallStatement(String name, int count) {
        this.name = name;
        this.count = count;
        init(name);
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
