// java-kind: library

package com.example;

import java.util.Map;

public class InitialisedMapOf {
    private final Map<String, String> index = Map.of("a", "b");

    public Map<String, String> index() {
        return index;
    }
}
