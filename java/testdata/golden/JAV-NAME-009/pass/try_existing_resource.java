// java-kind: library

package com.example;

import java.util.function.Consumer;

public class TryExistingResource {
    private final Consumer<AutoCloseable> closer = r -> {
        try (r) {
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    };
}
