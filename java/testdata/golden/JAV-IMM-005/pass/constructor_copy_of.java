// java-kind: library

package com.example;

import java.util.List;

public class ConstructorCopyOf {
    private final List<String> names;

    public ConstructorCopyOf(List<String> names) {
        this.names = List.copyOf(names);
    }

    public List<String> names() {
        return names;
    }
}
