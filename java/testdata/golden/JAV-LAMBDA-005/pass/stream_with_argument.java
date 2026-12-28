// java-kind: library

package com.example;

import java.util.List;

public class StreamWithArgument {
    List<String> names(Cache cache) {
        return cache.stream(10)
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
