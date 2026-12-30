// java-kind: library

package com.example;

import java.util.List;

public class CallAfterTerminal {
    String first(List<String> values) {
        return values.stream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .findFirst()
                .orElse("");
    }
}
