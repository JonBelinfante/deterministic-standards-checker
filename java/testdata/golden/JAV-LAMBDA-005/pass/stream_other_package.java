// java-kind: library

package com.example;

import com.example.util.Stream;
import java.util.List;

public class StreamOtherPackage {
    List<String> names() {
        return Stream.of("b", " a", "b")
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
