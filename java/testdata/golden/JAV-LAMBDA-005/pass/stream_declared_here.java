// java-kind: library

package com.example;

import java.util.List;

public class StreamDeclaredHere {
    private static final class Stream {
        static Stream of(String... values) {
            return new Stream();
        }
    }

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
