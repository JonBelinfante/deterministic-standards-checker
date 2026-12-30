// java-kind: library

package com.example;

import java.util.List;

public class CallsBeforeSource {
    List<String> names(Catalog catalog) {
        return catalog.owner().items().stream()
                .filter(v -> !v.isEmpty())
                .map(String::trim)
                .map(String::toLowerCase)
                .distinct()
                .sorted()
                .limit(10)
                .toList();
    }
}
