// java-kind: library

package com.example;

import java.util.List;

public class UnqualifiedStream extends Cache {
    List<String> names() {
        return stream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
