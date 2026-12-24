// java-kind: library

package com.example;

public class FullyQualified {
    java.util.function.Supplier<String> make() {
        return new java.util.function.Supplier<String>() {
            @Override
            public String get() {
                return "x";
            }
        };
    }
}
