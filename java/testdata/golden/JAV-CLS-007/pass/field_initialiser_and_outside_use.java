// java-kind: library

package com.example;

import java.util.function.Supplier;

public class FieldInitialiserAndOutsideUse {
    private Supplier<Integer> source = () -> this.source.get();

    Integer read() {
        return source.get();
    }
}
