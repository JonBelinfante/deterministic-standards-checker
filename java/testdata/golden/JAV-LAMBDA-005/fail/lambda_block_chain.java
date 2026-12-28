// java-kind: library

package com.example;

import java.util.List;

public class LambdaBlockChain {
    List<List<String>> names(List<List<String>> groups) {
        return groups.stream()
                .map(g -> {
                    return g.stream()
                            .filter(v -> !v.isEmpty())
                            .map(String::trim)
                            .map(String::toLowerCase)
                            .distinct()
                            .sorted()
                            .limit(10)
                            .toList();
                })
                .toList();
    }
}
