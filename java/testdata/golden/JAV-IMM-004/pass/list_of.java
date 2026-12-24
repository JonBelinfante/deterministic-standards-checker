// java-kind: library

package com.example;

import java.util.List;
import java.util.Map;
import java.util.Set;

public class ListOf {
    private static final List<String> NAMES = List.of("a");
    private static final Set<String> TAGS = Set.of("a");
    private static final Map<String, String> INDEX = Map.of("a", "b");
    private static final Map<String, String> ENTRIES = Map.ofEntries(Map.entry("a", "b"));
}
