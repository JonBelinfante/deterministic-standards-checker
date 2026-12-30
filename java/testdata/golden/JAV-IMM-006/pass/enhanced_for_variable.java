// java-kind: library

package com.example;

import java.util.List;
import java.util.Optional;

public class EnhancedForVariable {
    public int count(List<Optional<String>> values) {
        int total = 0;
        for (Optional<String> value : values) {
            total += value.isPresent() ? 1 : 0;
        }
        return total;
    }
}
