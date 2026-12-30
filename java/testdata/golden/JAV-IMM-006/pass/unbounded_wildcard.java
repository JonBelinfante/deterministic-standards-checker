// java-kind: library

package com.example;

import java.util.Optional;

public class UnboundedWildcard {
    private Optional<?> held;

    public UnboundedWildcard(Optional<?> held) {
        this.held = held;
    }

    public boolean isPresent(Optional<?> value) {
        return value.isPresent();
    }

    public record Pair(Optional<?> left, Optional<?> right) {
    }
}
