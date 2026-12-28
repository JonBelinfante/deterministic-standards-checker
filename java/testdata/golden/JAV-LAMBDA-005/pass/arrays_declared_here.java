// java-kind: library

package com.example;

import java.util.List;

public class ArraysDeclaredHere {
    private static final class Arrays {
        static Arrays stream(String[] values) {
            return new Arrays();
        }
    }

    List<String> names(String[] values) {
        return Arrays.stream(values)
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
