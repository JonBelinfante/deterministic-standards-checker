package com.example;

public final class NoKindLine {
    private final String name;
    private final int count;

    public NoKindLine(String name, int count) {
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
