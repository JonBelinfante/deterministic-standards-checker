// java-kind: library

package com.example;

import java.util.List;
import java.util.stream.Stream;

public class ChainInSourceArgument {
    List<List<String>> names(List<String> values) {
        return Stream.of(
                values.stream()
                        .filter(v -> !v.isEmpty())
                        .map(String::trim)
                        .map(String::toLowerCase)
                        .distinct()
                        .sorted()
                        .limit(10)
                        .toList())
                .toList();
    }
}
