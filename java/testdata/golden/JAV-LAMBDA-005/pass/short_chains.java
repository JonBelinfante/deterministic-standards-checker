// java-kind: library

package com.example;

import java.util.List;

public class ShortChains {
    List<String> copy(List<String> values) {
        return values.stream().toList();
    }

    long count(List<String> values) {
        return values.stream().filter(v -> !v.isEmpty()).count();
    }
}
