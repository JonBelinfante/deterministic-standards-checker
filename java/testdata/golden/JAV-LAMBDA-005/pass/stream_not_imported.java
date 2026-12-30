// java-kind: library

package com.example;

import java.util.List;

public class StreamNotImported {
    List<String> names() {
        return Stream.of("b", " a", "b")
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
