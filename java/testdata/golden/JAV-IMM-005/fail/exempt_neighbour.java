// java-kind: library

package com.example;

import java.util.List;

public class ExemptNeighbour {
    private final List<String> fixed = List.of();
    private final List<String> names;

    public ExemptNeighbour(List<String> names) {
        this.names = names;
    }

    public List<String> fixed() {
        return fixed;
    }

    public List<String> names() {
        return names;
    }
}
