// java-kind: library

package com.example;

import java.util.List;

public class ArraysFullyQualified {
    List<String> names(String[] values) {
        return java.util.Arrays.stream(values)
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
