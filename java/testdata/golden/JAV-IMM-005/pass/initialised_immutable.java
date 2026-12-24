// java-kind: library

package com.example;

import java.util.List;

public class InitialisedImmutable {
    private final List<String> names = immutableNames();

    public List<String> names() {
        return names;
    }

    private static List<String> immutableNames() {
        return List.of("a");
    }
}
