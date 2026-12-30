// java-kind: library

package com.example;

import java.util.List;

public class BracketedChainReceiver {
    int count(List<String> values) {
        return (values.stream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList()).size();
    }
}
