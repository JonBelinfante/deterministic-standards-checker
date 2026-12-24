// java-kind: library

package com.example;

import java.util.List;

public class ConstructorImmutableCall {
    private final List<String> names;

    public ConstructorImmutableCall(List<String> names) {
        this.names = immutableNames(names);
    }

    public List<String> names() {
        return names;
    }

    private static List<String> immutableNames(List<String> source) {
        return List.copyOf(source);
    }
}
