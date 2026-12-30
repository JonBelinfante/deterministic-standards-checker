// java-kind: library

package com.example;

import java.util.List;

public class ConstructorListOf {
    private final List<String> names;

    public ConstructorListOf() {
        this.names = List.of("a");
    }

    public List<String> names() {
        return names;
    }
}
