// java-kind: library

package com.example;

import java.util.List;

public class LongChainShortLambda {
    List<String> names(List<List<String>> groups) {
        return groups.stream()
                .filter(g -> !g.isEmpty())
                .map(g -> g.stream().findFirst().orElse(""))
                .map(String::trim)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
