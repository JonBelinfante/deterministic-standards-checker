// java-kind: library

package com.example;

import java.util.Arrays;
import java.util.List;

public class ArraysStreamSevenCalls {
    List<String> names(String[] values) {
        return Arrays.stream(values)
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
