// java-kind: library

package com.example;

import java.util.List;

public class NestedChainsEachShort {
    List<Integer> sizes(List<List<String>> groups) {
        return groups.stream()
                .filter(g -> !g.isEmpty())
                .map(g -> g.stream()
                        .filter(v -> !v.isEmpty())
                        .map(String::trim)
                        .distinct()
                        .toList())
                .map(List::size)
                .sorted()
                .toList();
    }
}
