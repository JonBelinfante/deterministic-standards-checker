// java-kind: library

package com.example;

import java.util.function.Function;

public class ResourceVariable {
    Function<String, String> make() throws Exception {
        try (AutoCloseable r = null) {
            return new Function<String, String>() {
                @Override
                public String apply(String r) {
                    return r;
                }
            };
        }
    }
}
