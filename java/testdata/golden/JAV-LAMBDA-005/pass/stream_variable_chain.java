// java-kind: library

package com.example;

import java.util.List;
import java.util.stream.Stream;

public class StreamVariableChain {
    List<String> names(Stream<String> pipeline) {
        return pipeline
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
