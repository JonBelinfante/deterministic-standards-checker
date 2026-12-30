// java-kind: library

package com.example;

import java.util.function.Supplier;

public class IfaceSupplier {
    Supplier<String> make() {
        return new Supplier<String>() {
            @Override
            public String get() {
                return "x";
            }
        };
    }
}
