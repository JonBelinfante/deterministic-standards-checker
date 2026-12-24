// java-kind: library

package com.example;

import java.util.List;

public class NotACollection {
    private final List<String> names;
    private final String label;

    public NotACollection(List<String> names, String label) {
        this.names = names;
        this.label = label;
    }

    public Iterable<String> names() {
        return names;
    }

    public String label() {
        return label;
    }
}
