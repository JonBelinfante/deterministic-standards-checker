// java-kind: library

package com.example;

import java.util.List;

public class ExplicitTypeArgument {
    List<String> names(List<String> values) {
        return values.stream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .<String>map(v -> v)
                .toList();
    }
}
