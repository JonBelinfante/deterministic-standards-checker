// java-kind: library

package com.example;

import java.util.List;

public class ThisReceiver {
    private final List<String> values = List.of();

    List<String> names() {
        return this.values.stream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
