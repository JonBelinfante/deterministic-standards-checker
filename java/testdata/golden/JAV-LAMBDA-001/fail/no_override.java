// java-kind: library

package com.example;

import java.util.function.Function;

public class NoOverride {
    Function<String, String> make() {
        return new Function<String, String>() {
            public String apply(String a) {
                return a;
            }
        };
    }
}
