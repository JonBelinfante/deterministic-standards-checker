// java-kind: library

package com.example;

import java.util.List;
import java.util.Optional;
import java.util.stream.IntStream;
import java.util.stream.Stream;

public class OtherSources {
    List<Integer> iterated() {
        return Stream.iterate(1, n -> n + 1)
                .filter(n -> n % 2 == 0)
                .map(n -> n * 3)
                .filter(n -> n > 5)
                .map(n -> n + 1)
                .limit(10)
                .sorted()
                .toList();
    }

    List<Integer> ranged() {
        return IntStream.range(0, 10)
                .filter(n -> n % 2 == 0)
                .map(n -> n * 3)
                .filter(n -> n > 5)
                .map(n -> n + 1)
                .limit(10)
                .boxed()
                .toList();
    }

    List<String> joined(Stream<String> first, Stream<String> second) {
        return Stream.concat(first, second)
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }

    String optional(String name) {
        return Optional.of(name)
                .map(String::trim)
                .map(String::strip)
                .map(String::toLowerCase)
                .filter(v -> !v.isEmpty())
                .map(String::intern)
                .map(String::toString)
                .orElse("");
    }
}
