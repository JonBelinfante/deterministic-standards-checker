// java-kind: library

package com.example;

import java.util.Collections;
import java.util.List;

public class ConstructorUnmodifiable {
    private final List<String> names;

    public ConstructorUnmodifiable(List<String> names) {
        this.names = Collections.unmodifiableList(names);
    }

    public List<String> names() {
        return names;
    }
}
