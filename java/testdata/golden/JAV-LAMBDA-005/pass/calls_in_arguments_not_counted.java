// java-kind: library

package com.example;

import java.util.Comparator;
import java.util.List;

public class CallsInArgumentsNotCounted {
    List<String> names(List<Item> items) {
        return items.stream()
                .filter(i -> !i.name().trim().isEmpty())
                .map(i -> i.name().trim().toLowerCase().strip())
                .map(String::trim)
                .distinct()
                .sorted(Comparator.comparing(String::length).reversed())
                .toList();
    }
}
