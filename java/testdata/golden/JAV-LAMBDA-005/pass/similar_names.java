// java-kind: library

package com.example;

import java.util.List;

public class SimilarNames {
    List<String> plural(Cache cache) {
        return cache.streams()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }

    List<String> prefixed(Cache cache) {
        return cache.upstream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
