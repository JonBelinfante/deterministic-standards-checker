// java-kind: library

package com.example;

import java.util.List;

public class AssignedChain {
    List<String> names(List<String> values) {
        List<String> names = values.stream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
        return names;
    }
}
