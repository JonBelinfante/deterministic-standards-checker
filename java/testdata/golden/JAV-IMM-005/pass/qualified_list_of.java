// java-kind: library

package com.example;

import java.util.List;

public class QualifiedListOf {
    private final List<String> items;

    public QualifiedListOf(String a) {
        this.items = java.util.List.of(a);
    }

    public List<String> items() {
        return items;
    }
}
