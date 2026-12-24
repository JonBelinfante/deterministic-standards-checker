// java-kind: library

package com.example;

import java.util.Set;

public class ConstructorSetOf {
    private final Set<String> names;

    public ConstructorSetOf() {
        this.names = Set.of("a");
    }

    public Set<String> names() {
        return names;
    }
}
