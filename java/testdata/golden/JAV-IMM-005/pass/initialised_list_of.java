// java-kind: library

package com.example;

import java.util.List;

public class InitialisedListOf {
    private final List<String> names = List.of("a");

    public List<String> names() {
        return names;
    }
}
