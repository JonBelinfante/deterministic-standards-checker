// java-kind: library

package com.example;

import java.util.Optional;

public class UnboundedWildcardArray {
    private Optional<?>[] held;

    public void accept(Optional<?>[] values) {
        this.held = values;
    }

    public void acceptAll(Optional<?>... values) {
        this.held = values;
    }
}
