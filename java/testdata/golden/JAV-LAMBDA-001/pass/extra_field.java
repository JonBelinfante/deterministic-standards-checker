// java-kind: library

package com.example;

import java.util.function.Function;

public class ExtraField {
    Function<String, String> make() {
        return new Function<String, String>() {
            private final String suffix = "x";

            @Override
            public String apply(String a) {
                return a;
            }
        };
    }
}
