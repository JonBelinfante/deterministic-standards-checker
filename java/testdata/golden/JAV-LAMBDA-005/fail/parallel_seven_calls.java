// java-kind: library

package com.example;

import java.util.List;

public class ParallelSevenCalls {
    List<String> names(List<String> values) {
        return values.parallelStream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
