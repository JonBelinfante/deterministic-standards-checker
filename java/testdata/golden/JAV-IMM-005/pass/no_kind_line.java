package com.example;

import java.util.List;

public class NoKindLine {
    private final List<String> names;

    public NoKindLine(List<String> names) {
        this.names = names;
    }

    public List<String> names() {
        return names;
    }
}
