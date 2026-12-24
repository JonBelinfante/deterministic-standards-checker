// java-kind: library

package com.example;

import java.util.function.Function;

public class FieldSameName {
    private final String a = "x";

    Function<String, String> make() {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                return a;
            }
        };
    }
}
