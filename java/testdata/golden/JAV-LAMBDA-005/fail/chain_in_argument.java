// java-kind: library

package com.example;

import java.util.List;
import java.util.stream.Stream;

public class ChainInArgument {
    Stream<String> both(List<String> first, List<String> second) {
        return Stream.concat(
                first.stream()
                        .filter(v -> !v.isEmpty())
                        .map(String::trim)
                        .map(String::toLowerCase)
                        .distinct()
                        .sorted()
                        .limit(10)
                        .skip(1),
                second.stream());
    }
}
