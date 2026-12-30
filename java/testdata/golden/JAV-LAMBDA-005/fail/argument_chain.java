// java-kind: library

package com.example;

import java.util.List;

public class ArgumentChain {
    void run(List<String> values) {
        consume(values.stream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList());
    }

    void consume(List<String> names) {
    }
}
