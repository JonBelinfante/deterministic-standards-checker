// java-kind: library

package com.example;

import java.util.Map;

public class InitialisedMapOfEntries {
    private final Map<String, String> index = Map.ofEntries(Map.entry("a", "b"));

    public Map<String, String> index() {
        return index;
    }
}
