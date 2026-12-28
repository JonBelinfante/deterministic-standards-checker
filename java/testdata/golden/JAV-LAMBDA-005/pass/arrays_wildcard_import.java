// java-kind: library

package com.example;

import java.util.*;

public class ArraysWildcardImport {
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
