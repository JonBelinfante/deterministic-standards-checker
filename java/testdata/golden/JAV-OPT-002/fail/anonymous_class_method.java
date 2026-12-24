// java-kind: library

package com.example;

import java.util.function.Supplier;

public class AnonymousClassMethod {
    public Supplier<String> make() {
        return new Supplier<>() {
            public String get() {
                return null;
            }
        };
    }
}
