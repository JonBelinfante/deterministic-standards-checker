// java-kind: library

package com.example;

import java.util.List;

public class TenCallsOneFinding {
    List<String> names(List<String> values) {
        return values.stream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .skip(1)
                .filter(v -> v.length() > 1)
                .map(String::strip)
                .toList();
    }
}
