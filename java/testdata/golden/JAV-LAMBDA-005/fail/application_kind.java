// java-kind: application

package com.example;

import java.util.List;

public class ApplicationKind {
    public static void main(String[] args) {
        List<String> values = List.of(args);
        List<String> names = values.stream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
        System.out.println(names);
    }
}
