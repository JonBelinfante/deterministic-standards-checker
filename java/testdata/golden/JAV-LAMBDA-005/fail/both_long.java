// java-kind: library

package com.example;

import java.util.List;

public class BothLong {
    List<String> names(List<List<String>> groups) {
        return groups.stream()
                .filter(g -> !g.isEmpty())
                .map(g -> g.stream()
                        .filter(v -> !v.isEmpty())
                        .map(String::trim)
                        .map(String::toLowerCase)
                        .distinct()
                        .sorted()
                        .limit(10)
                        .findFirst()
                        .orElse(""))
                .map(String::strip)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
