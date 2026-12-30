// java-kind: library

package com.example;

import java.util.function.Supplier;

public class FieldReadOnlyInOwnInitialiser {
    private Supplier<Integer> source = () -> this.source.get();
}
