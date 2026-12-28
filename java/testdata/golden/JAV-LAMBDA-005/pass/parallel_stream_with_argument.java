// java-kind: library

package com.example;

import java.util.List;

public class ParallelStreamWithArgument {
    List<String> names(Cache cache) {
        return cache.parallelStream(4)
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
