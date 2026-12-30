// java-kind: library

package com.example;

import java.util.List;

public class StreamFullyQualified {
    List<String> names() {
        return java.util.stream.Stream.of("b", " a", "b")
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
