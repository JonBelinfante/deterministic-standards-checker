// java-kind: library

package com.example;

import java.util.Set;

public class InitialisedSetOf {
    private final Set<String> names = Set.of("a");

    public Set<String> names() {
        return names;
    }
}
