// java-kind: library

package com.example;

import java.util.function.Function;

public class ResourceVariableClosed {
    Function<String, String> make() throws Exception {
        try (AutoCloseable r = null) {
            step();
        }
        return new Function<String, String>() {
            @Override
            public String apply(String r) {
                return r;
            }
        };
    }

    void step() {
    }
}
