// java-kind: library

package com.example;

import java.util.List;
import java.util.stream.Stream;

public class StreamOfSevenCalls {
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
