// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Supplier;

public class LambdaReturn {
    private final List<String> names;

    public LambdaReturn(List<String> names) {
        this.names = names;
    }

    public List<String> snapshot() {
        Supplier<List<String>> supplier = () -> {
            return names;
        };
        return List.copyOf(supplier.get());
    }
}
