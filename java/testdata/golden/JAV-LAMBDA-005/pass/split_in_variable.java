// java-kind: library

package com.example;

import java.util.List;
import java.util.stream.Stream;

public class SplitInVariable {
    List<String> names(List<String> values) {
        Stream<String> cleaned = values.stream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase);
        return cleaned
                .distinct()
                .sorted()
                .limit(10)
                .skip(1)
                .toList();
    }
}
